"""
Submission preparation script.
Prepares the codebase for ZIP submission by cleaning and organizing files.
"""

import os
import shutil
import logging
from pathlib import Path
from typing import List, Set
import zipfile
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Files and directories to exclude from submission
EXCLUDE_PATTERNS = {
    # Python cache
    '__pycache__',
    '*.pyc',
    '*.pyo',
    '*.pyd',
    '.Python',
    
    # Virtual environment
    '.venv',
    'venv',
    'env',
    'ENV',
    
    # IDE
    '.vscode',
    '.idea',
    '*.swp',
    '*.swo',
    '*~',
    '.DS_Store',
    
    # Git
    '.git',
    '.gitignore',
    
    # Temporary files
    '*.log',
    '*.tmp',
    'tmp',
    'temp',
    
    # Data (if large)
    'data/narratives/*.txt',  # Keep structure but not large files
    'data/embeddings',
    'data/cache',
    
    # Output (generated files)
    'output/*.txt',
    'output/*.json',
    'output/*.csv',
    
    # Test results
    'results.csv',
    'prediction.txt',
    'details.json',
}

# Required files for submission
REQUIRED_FILES = {
    'run_pipeline.py',
    'quick_start.py',
    'main.py',
    'requirements.txt',
    'README.md',
    'configs/config.yaml',
}


class SubmissionPreparer:
    """
    Prepares codebase for ZIP submission.
    """
    
    def __init__(self, project_root: str = "."):
        """
        Initialize submission preparer.
        
        Args:
            project_root: Root directory of the project
        """
        self.project_root = Path(project_root)
        self.submission_dir = self.project_root / "submission"
        
    def should_exclude(self, path: Path) -> bool:
        """
        Check if path should be excluded.
        
        Args:
            path: Path to check
            
        Returns:
            True if should be excluded
        """
        path_str = str(path.relative_to(self.project_root))
        
        for pattern in EXCLUDE_PATTERNS:
            if pattern.endswith('*'):
                # Prefix match
                if path_str.startswith(pattern[:-1]):
                    return True
            elif pattern.startswith('*'):
                # Suffix match
                if path_str.endswith(pattern[1:]):
                    return True
            elif '*' in pattern:
                # Glob pattern
                if path.match(pattern):
                    return True
            else:
                # Exact match or directory
                if path_str == pattern or path.name == pattern:
                    return True
        
        return False
    
    def clean_pycache(self):
        """Remove all __pycache__ directories."""
        logger.info("Cleaning __pycache__ directories...")
        
        count = 0
        for pycache in self.project_root.rglob('__pycache__'):
            shutil.rmtree(pycache)
            count += 1
        
        logger.info(f"Removed {count} __pycache__ directories")
    
    def clean_pyc_files(self):
        """Remove all .pyc files."""
        logger.info("Cleaning .pyc files...")
        
        count = 0
        for pyc in self.project_root.rglob('*.pyc'):
            pyc.unlink()
            count += 1
        
        logger.info(f"Removed {count} .pyc files")
    
    def verify_required_files(self) -> List[str]:
        """
        Verify all required files exist.
        
        Returns:
            List of missing files
        """
        logger.info("Verifying required files...")
        
        missing = []
        for required in REQUIRED_FILES:
            if not (self.project_root / required).exists():
                missing.append(required)
                logger.error(f"✗ Missing required file: {required}")
            else:
                logger.info(f"✓ Found: {required}")
        
        return missing
    
    def copy_to_submission(self):
        """Copy project files to submission directory."""
        logger.info(f"Copying files to {self.submission_dir}...")
        
        # Remove old submission directory
        if self.submission_dir.exists():
            shutil.rmtree(self.submission_dir)
        
        self.submission_dir.mkdir(parents=True)
        
        copied = 0
        excluded = 0
        
        for item in self.project_root.rglob('*'):
            if item.is_file():
                # Check if should exclude
                if self.should_exclude(item):
                    excluded += 1
                    continue
                
                # Copy to submission
                relative_path = item.relative_to(self.project_root)
                dest_path = self.submission_dir / relative_path
                
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, dest_path)
                copied += 1
        
        logger.info(f"Copied {copied} files, excluded {excluded} files")
    
    def create_zip(self, output_name: str = None) -> Path:
        """
        Create ZIP archive of submission.
        
        Args:
            output_name: Name of ZIP file (default: project_name_YYYYMMDD.zip)
            
        Returns:
            Path to created ZIP file
        """
        if output_name is None:
            timestamp = datetime.now().strftime("%Y%m%d")
            project_name = self.project_root.name
            output_name = f"{project_name}_submission_{timestamp}.zip"
        
        zip_path = self.project_root / output_name
        
        logger.info(f"Creating ZIP archive: {zip_path}")
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for item in self.submission_dir.rglob('*'):
                if item.is_file():
                    arcname = item.relative_to(self.submission_dir)
                    zipf.write(item, arcname)
        
        # Get ZIP size
        size_mb = zip_path.stat().st_size / (1024 * 1024)
        logger.info(f"Created ZIP archive: {zip_path} ({size_mb:.2f} MB)")
        
        return zip_path
    
    def prepare(self, create_zip: bool = True) -> Path:
        """
        Run full submission preparation.
        
        Args:
            create_zip: Whether to create ZIP archive
            
        Returns:
            Path to ZIP file (if created) or submission directory
        """
        logger.info("="*60)
        logger.info("PREPARING SUBMISSION")
        logger.info("="*60)
        
        # Clean
        self.clean_pycache()
        self.clean_pyc_files()
        
        # Verify
        missing = self.verify_required_files()
        if missing:
            logger.error(f"Cannot proceed - missing required files: {missing}")
            raise FileNotFoundError(f"Missing required files: {missing}")
        
        # Copy
        self.copy_to_submission()
        
        # Create ZIP
        if create_zip:
            zip_path = self.create_zip()
            
            logger.info("="*60)
            logger.info("SUBMISSION READY")
            logger.info("="*60)
            logger.info(f"ZIP file: {zip_path}")
            logger.info(f"Submission directory: {self.submission_dir}")
            logger.info("="*60)
            
            return zip_path
        else:
            logger.info("="*60)
            logger.info("SUBMISSION DIRECTORY READY")
            logger.info("="*60)
            logger.info(f"Directory: {self.submission_dir}")
            logger.info("="*60)
            
            return self.submission_dir


def main():
    """Main entry point for submission preparation."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Prepare codebase for ZIP submission'
    )
    parser.add_argument(
        '--no-zip',
        action='store_true',
        help='Do not create ZIP archive, only prepare directory'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output ZIP filename'
    )
    
    args = parser.parse_args()
    
    try:
        preparer = SubmissionPreparer()
        result = preparer.prepare(create_zip=not args.no_zip)
        
        print(f"\n✓ Submission prepared successfully: {result}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Submission preparation failed: {str(e)}", exc_info=True)
        return 1


if __name__ == '__main__':
    import sys
    sys.exit(main())
