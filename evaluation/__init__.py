"""
Evaluation module for metrics and output generation.

Includes CSV generation for hackathon submissions and validation checks.
"""

from .csv_generator import (
    ResultsCSVGenerator,
    generate_results_csv,
    generate_results_csv_batch,
    validate_csv_format,
    print_csv_preview
)
from .validation import (
    PipelineValidator,
    validate_output_files,
    compute_file_hash
)

__all__ = [
    'ResultsCSVGenerator',
    'generate_results_csv',
    'generate_results_csv_batch',
    'validate_csv_format',
    'print_csv_preview',
    'PipelineValidator',
    'validate_output_files',
    'compute_file_hash'
]
