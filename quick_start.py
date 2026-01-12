#!/usr/bin/env python
"""
Quick start script for the Character Backstory Causal Validator.
Demonstrates how the system validates if a proposed backstory can causally
produce observed events in a novel through constraint-based reasoning.
"""

import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_example_data():
    """Create example narrative and backstory."""
    data_dir = Path("data/examples")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Example narrative
    narrative = """
Chapter 1: The Beginning

Sarah grew up in Portland, Oregon, the daughter of two teachers. From a young age, 
she showed exceptional talent in mathematics and science. Her parents encouraged her 
curiosity, buying her science kits and taking her to museums every weekend.

At age fifteen, Sarah won the state science fair with a project on renewable energy. 
This achievement caught the attention of MIT, which offered her early admission. She 
accepted and moved to Cambridge at sixteen.

Chapter 2: College Years

At MIT, Sarah thrived. She double-majored in Physics and Environmental Engineering, 
graduating summa cum laude at age twenty. Her thesis on solar panel efficiency was 
published in a prestigious journal and earned her a research grant.

During her junior year, Sarah met David, a fellow engineering student. They bonded 
over their shared passion for sustainable technology and began dating. After 
graduation, they both accepted positions at a clean energy startup in California.

Chapter 3: Career and Beyond

Sarah and David moved to San Francisco and poured their energy into the startup. 
Within five years, their company developed breakthrough battery technology that 
revolutionized electric vehicles. Sarah became the company's Chief Technology Officer.

At age thirty, Sarah married David in a small ceremony in Portland, surrounded by 
family and friends. Her parents were proud of everything she had accomplished, seeing 
their encouragement bear fruit in her remarkable career and happy life.
"""
    
    # Matching backstory (should be consistent)
    backstory_consistent = """
Sarah was born in Portland to teacher parents who encouraged her interest in science. 
At fifteen, she won a state science fair, leading to early admission to MIT. She 
studied Physics and Environmental Engineering, graduating with honors at twenty.

At MIT, Sarah met David, and they both joined a clean energy startup after graduation. 
They moved to San Francisco and helped develop breakthrough battery technology. Sarah 
became CTO and married David at thirty.
"""
    
    # Contradicting backstory (should be inconsistent)
    backstory_inconsistent = """
Sarah was born in Seattle to doctor parents. She struggled with mathematics in school 
and never participated in science fairs. She attended a local community college and 
studied art history, graduating at twenty-five.

Sarah never met anyone named David. She moved to New York alone and worked as a 
freelance graphic designer. She never married and had no interest in technology or 
engineering.
"""
    
    # Write files
    with open(data_dir / "narrative.txt", 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    with open(data_dir / "backstory_consistent.txt", 'w', encoding='utf-8') as f:
        f.write(backstory_consistent)
    
    with open(data_dir / "backstory_inconsistent.txt", 'w', encoding='utf-8') as f:
        f.write(backstory_inconsistent)
    
    logger.info(f"Created example data in {data_dir}")
    
    return data_dir


def run_example(data_dir: Path):
    """Run pipeline on example data."""
    from run_pipeline import PipelineRunner
    
    narrative_path = data_dir / "narrative.txt"
    
    # Test 1: Consistent backstory
    logger.info("\n" + "="*60)
    logger.info("TEST 1: CONSISTENT BACKSTORY")
    logger.info("="*60)
    
    runner = PipelineRunner()
    result1 = runner.run(
        narrative_path=str(narrative_path),
        backstory_path=str(data_dir / "backstory_consistent.txt"),
        output_path="output/example_consistent_prediction.txt",
        csv_output="output/example_consistent_results.csv",
        story_id="example_consistent"
    )
    
    # Test 2: Inconsistent backstory
    logger.info("\n" + "="*60)
    logger.info("TEST 2: INCONSISTENT BACKSTORY")
    logger.info("="*60)
    
    result2 = runner.run(
        narrative_path=str(narrative_path),
        backstory_path=str(data_dir / "backstory_inconsistent.txt"),
        output_path="output/example_inconsistent_prediction.txt",
        csv_output="output/example_inconsistent_results.csv",
        story_id="example_inconsistent"
    )
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("EXAMPLE RUN COMPLETE")
    logger.info("="*60)
    logger.info(f"Test 1 (should be consistent): {result1['prediction']} ({'✓ PASS' if result1['prediction'] == 1 else '✗ FAIL'})")
    logger.info(f"Test 2 (should be inconsistent): {result2['prediction']} ({'✓ PASS' if result2['prediction'] == 0 else '✗ FAIL'})")
    logger.info("="*60)


def main():
    """Run quick start example."""
    logger.info("="*60)
    logger.info("CHARACTER BACKSTORY CAUSAL VALIDATOR - QUICK START")
    logger.info("="*60)
    logger.info("Input: Complete novel + hypothetical backstory")
    logger.info("Question: Can character's later actions/decisions/outcomes")
    logger.info("          logically arise from the proposed past?")
    logger.info("Checks: Deep narrative incompatibilities")
    logger.info("="*60)
    
    try:
        # Create example data
        data_dir = create_example_data()
        
        # Run examples
        run_example(data_dir)
        
        logger.info("\n✓ Quick start completed successfully!")
        logger.info("\nNext steps:")
        logger.info("  1. Check the output/ directory for results")
        logger.info("  2. Review CSV files with evidence rationales")
        logger.info("  3. Run on your own data:")
        logger.info("     python run_pipeline.py --narrative your_novel.txt --backstory character_backstory.txt --csv results.csv")
        logger.info("  4. Read CAUSAL_VALIDATION.md to understand the reasoning approach")
        
    except Exception as e:
        logger.error(f"Quick start failed: {str(e)}", exc_info=True)
        return 1
    
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())
