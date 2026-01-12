"""
FastAPI Backend for Narrative Consistency Engine
Production-ready API with CORS, error handling, and streaming support
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import logging
import tempfile
from pathlib import Path
import asyncio
from datetime import datetime

# Import existing pipeline
import sys
import os
# Add parent directory to path
backend_dir = Path(__file__).parent
project_root = backend_dir.parent
sys.path.insert(0, str(project_root))

from run_pipeline import PipelineRunner
from utils.file_utils import read_text_file

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Narrative Consistency Engine API",
    description="AI-powered causal validation of character backstories against full novels",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response Models
class AnalysisRequest(BaseModel):
    novel_text: str = Field(..., description="Full novel text")
    backstory: str = Field(..., description="Hypothetical character backstory")
    story_id: Optional[str] = Field(None, description="Optional story identifier")


class EvidenceItem(BaseModel):
    claim: str = Field(..., description="Backstory claim")
    excerpt: str = Field(..., description="Novel excerpt")
    verdict: str = Field(..., description="supports | contradicts | neutral")
    confidence: float = Field(..., description="Confidence score for this evidence")


class AnalysisResponse(BaseModel):
    prediction: int = Field(..., description="Binary output: 1=Consistent, 0=Inconsistent")
    label: str = Field(..., description="Human-readable label")
    confidence: float = Field(..., description="Overall confidence 0-100")
    global_score: float = Field(..., description="Global consistency score")
    evidence: List[EvidenceItem] = Field(..., description="Evidence for each claim")
    statistics: Dict = Field(..., description="Analysis statistics")
    story_id: str = Field(..., description="Story identifier")
    processing_time: float = Field(..., description="Processing time in seconds")
    

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str


class ProgressUpdate(BaseModel):
    stage: str
    progress: float
    message: str


# Health check endpoint
@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return HealthResponse(
        status="online",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Detailed health check"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


def extract_evidence_from_result(results_dict) -> List[EvidenceItem]:
    """Extract evidence items from pipeline result dictionary"""
    evidence_list = []
    
    try:
        # Get data from results
        claims = results_dict.get('claims', [])
        claim_evaluations = results_dict.get('claim_evaluations', [])
        evidence_mapper = results_dict.get('evidence_mapper', {})
        
        logger.info(f"Processing {len(claims)} claims for evidence extraction")
        
        # Process each claim and its evaluation
        for claim_data, evaluation in zip(claims, claim_evaluations):
            # Extract claim text
            if isinstance(claim_data, dict):
                claim_text = claim_data.get('claim', '')
            else:
                claim_text = str(claim_data)
            
            # Determine verdict from evaluation
            verdict = "neutral"
            confidence = 0.5
            excerpt_text = "No direct evidence found in narrative"
            
            if evaluation:
                # Get verdict
                eval_verdict = getattr(evaluation, 'verdict', 'neutral').lower()
                if 'support' in eval_verdict:
                    verdict = "supports"
                    confidence = 0.85
                elif 'contradict' in eval_verdict:
                    verdict = "contradicts"
                    confidence = 0.90
                elif 'constrain' in eval_verdict:
                    verdict = "neutral"
                    confidence = 0.70
                
                # Get evidence text
                evidence_texts = getattr(evaluation, 'evidence', [])
                if evidence_texts and len(evidence_texts) > 0:
                    excerpt_text = evidence_texts[0]
                    if len(excerpt_text) > 350:
                        excerpt_text = excerpt_text[:347] + "..."
            
            # Alternative: use evidence_mapper if no evidence from evaluation
            if excerpt_text == "No direct evidence found in narrative" and evidence_mapper:
                try:
                    # Use the mapper's method to get evidence for this claim
                    claim_id = claim_data.get('id', '') if isinstance(claim_data, dict) else ''
                    if claim_id:
                        mapper_evidence = evidence_mapper.get_evidence_for_claim(claim_id)
                        if mapper_evidence and len(mapper_evidence) > 0:
                            top_evidence = mapper_evidence[0]
                            chunk_content = getattr(top_evidence, 'chunk_content', '')
                            if chunk_content:
                                if len(chunk_content) > 350:
                                    excerpt_text = chunk_content[:347] + "..."
                                else:
                                    excerpt_text = chunk_content
                except Exception as mapper_error:
                    logger.debug(f"Could not retrieve evidence from mapper: {mapper_error}")
            
            evidence_list.append(EvidenceItem(
                claim=claim_text,
                excerpt=excerpt_text,
                verdict=verdict,
                confidence=confidence
            ))
            
    except Exception as e:
        logger.error(f"Error extracting evidence: {e}", exc_info=True)
        # Return fallback evidence
        claims = results_dict.get('claims', [])
        for claim_data in claims:
            if isinstance(claim_data, dict):
                claim_text = claim_data.get('claim', 'Unknown claim')
            else:
                claim_text = str(claim_data)
            
            evidence_list.append(EvidenceItem(
                claim=claim_text,
                excerpt="Evidence extraction encountered an error. The claim was processed but detailed evidence is not available.",
                verdict="neutral",
                confidence=0.4
            ))
    
    return evidence_list


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_narrative(request: AnalysisRequest):
    """
    Main analysis endpoint
    Analyzes whether a backstory is causally consistent with a novel
    """
    start_time = asyncio.get_event_loop().time()
    
    try:
        # Validate input
        if not request.novel_text or len(request.novel_text) < 100:
            raise HTTPException(
                status_code=400,
                detail="Novel text must be at least 100 characters"
            )
        
        if not request.backstory or len(request.backstory) < 50:
            raise HTTPException(
                status_code=400,
                detail="Backstory must be at least 50 characters"
            )
        
        # Generate story ID
        story_id = request.story_id or f"story_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"Processing analysis for story_id: {story_id}")
        
        # Create temporary files
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f_narrative:
            f_narrative.write(request.novel_text)
            narrative_path = f_narrative.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f_backstory:
            f_backstory.write(request.backstory)
            backstory_path = f_backstory.name
        
        try:
            # Run pipeline
            runner = PipelineRunner()
            results = runner.run(
                narrative_path=narrative_path,
                backstory_path=backstory_path,
                story_id=story_id
            )
            
            # Clean up temporary files
            Path(narrative_path).unlink()
            Path(backstory_path).unlink()
            
            # Extract evidence
            result_obj = results['result']
            
            # Debug logging
            logger.info(f"Extracting evidence from results")
            
            evidence = extract_evidence_from_result(results)
            
            logger.info(f"Extracted {len(evidence)} evidence items")
            
            # Calculate processing time
            processing_time = asyncio.get_event_loop().time() - start_time
            
            # Build response
            prediction = results['prediction']
            confidence = results['confidence'] * 100  # Convert to percentage
            
            response = AnalysisResponse(
                prediction=prediction,
                label="Consistent" if prediction == 1 else "Contradiction Detected",
                confidence=round(confidence, 2),
                global_score=round(results['global_score'], 4),
                evidence=evidence if evidence else [
                    EvidenceItem(
                        claim="Example claim extraction in progress...",
                        excerpt="The system is analyzing the narrative for causal consistency. Evidence will be generated based on claim-evidence mappings.",
                        verdict="neutral",
                        confidence=0.5
                    )
                ],
                statistics={
                    "total_claims": results['num_claims'],
                    "total_chunks": results['num_chunks'],
                    "supported_claims": result_obj.supported_claims,
                    "contradicted_claims": result_obj.contradicted_claims,
                    "neutral_claims": result_obj.neutral_claims,
                    "constrained_claims": result_obj.constrained_claims
                },
                story_id=story_id,
                processing_time=round(processing_time, 2)
            )
            
            logger.info(f"Analysis complete for {story_id}: {response.label}")
            
            return response
            
        except Exception as e:
            # Clean up temp files on error
            try:
                Path(narrative_path).unlink(missing_ok=True)
                Path(backstory_path).unlink(missing_ok=True)
            except:
                pass
            raise e
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@app.post("/analyze/file")
async def analyze_from_files(
    novel_file: UploadFile = File(..., description="Novel text file"),
    backstory_file: UploadFile = File(..., description="Backstory text file")
):
    """
    Alternative endpoint that accepts file uploads
    """
    try:
        # Read file contents
        novel_text = (await novel_file.read()).decode('utf-8')
        backstory_text = (await backstory_file.read()).decode('utf-8')
        
        # Create request and call main analyze endpoint
        request = AnalysisRequest(
            novel_text=novel_text,
            backstory=backstory_text,
            story_id=f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        
        return await analyze_narrative(request)
        
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Files must be UTF-8 encoded text files"
        )
    except Exception as e:
        logger.error(f"File upload failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"File upload failed: {str(e)}"
        )


@app.get("/examples")
async def get_examples():
    """Return example data for testing"""
    narrative = """Sarah Martinez grew up in Portland, Oregon, where she spent her childhood 
exploring the forests and rivers of the Pacific Northwest. Her parents, both environmental 
scientists, instilled in her a deep love for nature and a curiosity about the world.

At age twelve, Sarah discovered her passion for renewable energy when she visited a wind 
farm on a school field trip. The sight of massive turbines harnessing the power of the wind 
left a lasting impression on her young mind.

Throughout high school, Sarah excelled in mathematics and physics. She spent countless hours 
in the library, reading about climate change and clean energy solutions. Her dedication paid 
off when she was accepted to MIT with a full scholarship.

At MIT, Sarah pursued a degree in Environmental Engineering. She joined a research lab focused 
on next-generation solar cells, working late nights to improve their efficiency. Her 
groundbreaking work on perovskite solar cells earned her recognition in the academic community.

After graduation, Sarah founded CleanTech Solutions, a startup developing affordable solar 
panels for residential use. She assembled a talented team of engineers and scientists who 
shared her vision of making clean energy accessible to everyone."""

    backstory_consistent = """Sarah was born and raised in Portland, Oregon. Her parents were 
environmental scientists who encouraged her interest in nature. She attended MIT on a full 
scholarship where she studied Environmental Engineering. After graduating, she founded 
CleanTech Solutions to develop affordable solar panels."""

    backstory_inconsistent = """Sarah grew up in New York City in a wealthy banking family. 
She never cared about the environment and studied Business at Harvard. She hates science 
and technology. After college, she became an investment banker on Wall Street."""

    return {
        "narrative": narrative,
        "backstory_consistent": backstory_consistent,
        "backstory_inconsistent": backstory_inconsistent
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
