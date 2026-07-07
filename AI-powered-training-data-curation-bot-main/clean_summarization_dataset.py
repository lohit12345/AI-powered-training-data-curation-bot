#!/usr/bin/env python3
"""
JSON Dataset Cleaner for Text Summarization Training

This script cleans noisy scraped content from JSON datasets intended for 
text summarization model training.

Usage:
    python clean_summarization_dataset.py --input dataset.json --output cleaned_dataset.json
    python clean_summarization_dataset.py --input dataset.json --output cleaned_dataset.json --verbose
"""

import json
import re
import argparse
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class CleaningStats:
    """Statistics for dataset cleaning process"""
    original_samples: int = 0
    cleaned_samples: int = 0
    removed_noisy_input: int = 0
    removed_noisy_result: int = 0
    removed_too_short: int = 0
    removed_broken_sentences: int = 0


class DatasetCleaner:
    """Comprehensive dataset cleaner for text summarization"""
    
    def __init__(self, min_input_length: int = 50, min_result_length: int = 10):
        self.min_input_length = min_input_length
        self.min_result_length = min_result_length
        self.stats = CleaningStats()
        
        # Compile regex patterns for efficiency
        self.page_number_pattern = re.compile(r'Page\s+\d+:?\s*$', re.MULTILINE | re.IGNORECASE)
        self.page_number_inline_pattern = re.compile(r'Page\s+\d+:?\s*', re.IGNORECASE)
        self.symbols_pattern = re.compile(r'[■\u0007\t]')
        self.dash_pattern = re.compile(r'^-{3,}$', re.MULTILINE)
        self.url_pattern = re.compile(r'https?://[^\s<>"]+|www\.[^\s<>"]+')
        self.timestamp_pattern = re.compile(r'\d{1,2}:\d{2}(?:\s*[AP]M)?|\d{4}-\d{2}-\d{2}')
        self.extra_whitespace_pattern = re.compile(r'\s+')
        self.repetitive_header_pattern = re.compile(r'(.{10,})\1{2,}', re.MULTILINE)
        
        # Summary cleaning patterns
        self.summary_intro_pattern = re.compile(
            r'^.*?(?:Here is|This is|Below is|The following is).*?(?:summary|summary of|summar).{0,20}?\s*[:\-]?\s*',
            re.IGNORECASE
        )
        self.repetitive_phrase_pattern = re.compile(
            r'(?:highly accurate|dense and insightful|comprehensive|detailed|concise|brief)\s+(?:summary|overview|synopsis)',
            re.IGNORECASE
        )
        
        # Noisy result indicators
        self.noisy_result_patterns = [
            re.compile(r'Input contains noisy web markup', re.IGNORECASE),
            re.compile(r'Unable to process|Cannot process|Processing failed', re.IGNORECASE),
            re.compile(r'No meaningful content|Insufficient content', re.IGNORECASE),
            re.compile(r'Error|Invalid|Failed', re.IGNORECASE)
        ]
    
    def clean_input_text(self, text: str) -> Optional[str]:
        """Clean the input text field according to specified rules"""
        if not text or not isinstance(text, str):
            return None
        
        # Remove page numbers (both standalone and inline)
        text = self.page_number_pattern.sub('', text)
        text = self.page_number_inline_pattern.sub('', text)
        
        # Remove unwanted symbols
        text = self.symbols_pattern.sub(' ', text)
        text = self.dash_pattern.sub('', text)
        
        # Remove URLs and timestamps
        text = self.url_pattern.sub('', text)
        text = self.timestamp_pattern.sub('', text)
        
        # Remove repetitive headers/footers
        text = self.repetitive_header_pattern.sub(r'\1', text)
        
        # Normalize whitespace
        text = self.extra_whitespace_pattern.sub(' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        # Check if text is too short after cleaning
        if len(text) < self.min_input_length:
            return None
        
        # Check for broken sentences (basic heuristic)
        sentences = text.split('. ')
        complete_sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
        
        if len(complete_sentences) < 2:  # Need at least 2 complete sentences
            return None
        
        return text
    
    def clean_result_text(self, text: str) -> Optional[str]:
        """Clean the result/summary text field"""
        if not text or not isinstance(text, str):
            return None
        
        # Check for noisy result indicators first
        for pattern in self.noisy_result_patterns:
            if pattern.search(text):
                return None
        
        # Remove introductory phrases
        text = self.summary_intro_pattern.sub('', text)
        
        # Remove repetitive quality descriptors
        text = self.repetitive_phrase_pattern.sub('summary', text)
        
        # Remove unwanted symbols and normalize whitespace
        text = self.symbols_pattern.sub(' ', text)
        text = self.extra_whitespace_pattern.sub(' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        # Check minimum length
        if len(text) < self.min_result_length:
            return None
        
        return text
    
    def is_valid_sample(self, sample: Dict[str, Any]) -> bool:
        """Check if a sample is valid for training"""
        if not isinstance(sample, dict):
            return False
        
        if 'Input' not in sample or 'Result' not in sample:
            return False
        
        input_text = sample.get('Input', '')
        result_text = sample.get('Result', '')
        
        # Check for None or empty values
        if not input_text or not result_text:
            return False
        
        # Check for string types
        if not isinstance(input_text, str) or not isinstance(result_text, str):
            return False
        
        return True
    
    def clean_sample(self, sample: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Clean a single sample"""
        if not self.is_valid_sample(sample):
            return None
        
        original_input = sample['Input']
        original_result = sample['Result']
        
        # Clean input text
        cleaned_input = self.clean_input_text(original_input)
        if cleaned_input is None:
            self.stats.removed_noisy_input += 1
            return None
        
        # Clean result text
        cleaned_result = self.clean_result_text(original_result)
        if cleaned_result is None:
            self.stats.removed_noisy_result += 1
            return None
        
        # Create cleaned sample
        cleaned_sample = {
            'Input': cleaned_input,
            'Result': cleaned_result
        }
        
        return cleaned_sample
    
    def clean_dataset(self, input_path: Path, output_path: Path, verbose: bool = False) -> CleaningStats:
        """Clean the entire dataset"""
        # Setup logging
        logging.basicConfig(
            level=logging.INFO if verbose else logging.WARNING,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        logger = logging.getLogger(__name__)
        
        logger.info(f"Loading dataset from {input_path}")
        
        # Load input dataset
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                if input_path.suffix.lower() == '.jsonl':
                    # Handle JSONL format
                    dataset = []
                    for line in f:
                        line = line.strip()
                        if line:
                            dataset.append(json.loads(line))
                else:
                    # Handle regular JSON
                    dataset = json.load(f)
        except Exception as e:
            logger.error(f"Error loading input file: {e}")
            raise
        
        # Handle different dataset structures
        if isinstance(dataset, list):
            samples = dataset
        elif isinstance(dataset, dict) and 'data' in dataset:
            samples = dataset['data']
        else:
            raise ValueError("Unsupported dataset format. Expected list or dict with 'data' key.")
        
        self.stats.original_samples = len(samples)
        logger.info(f"Processing {self.stats.original_samples} samples")
        
        # Clean samples
        cleaned_samples = []
        for i, sample in enumerate(samples):
            if verbose and (i + 1) % 100 == 0:
                logger.info(f"Processed {i + 1}/{self.stats.original_samples} samples")
            
            cleaned_sample = self.clean_sample(sample)
            if cleaned_sample:
                cleaned_samples.append(cleaned_sample)
        
        self.stats.cleaned_samples = len(cleaned_samples)
        
        # Prepare output dataset
        if isinstance(dataset, dict) and 'data' in dataset:
            output_dataset = dataset.copy()
            output_dataset['data'] = cleaned_samples
        else:
            output_dataset = cleaned_samples
        
        # Save cleaned dataset
        logger.info(f"Saving cleaned dataset to {output_path}")
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                if output_path.suffix.lower() == '.jsonl':
                    # Save as JSONL
                    for sample in cleaned_samples:
                        f.write(json.dumps(sample, ensure_ascii=False) + '\n')
                else:
                    # Save as regular JSON
                    json.dump(output_dataset, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error saving output file: {e}")
            raise
        
        return self.stats
    
    def print_stats(self):
        """Print cleaning statistics"""
        print("\n" + "="*50)
        print("DATASET CLEANING STATISTICS")
        print("="*50)
        print(f"Original samples:     {self.stats.original_samples:,}")
        print(f"Cleaned samples:     {self.stats.cleaned_samples:,}")
        print(f"Removed (noisy input): {self.stats.removed_noisy_input:,}")
        print(f"Removed (noisy result): {self.stats.removed_noisy_result:,}")
        print(f"Removed (too short):   {self.stats.removed_too_short:,}")
        print(f"Removed (broken):      {self.stats.removed_broken_sentences:,}")
        print(f"Retention rate:       {(self.stats.cleaned_samples/self.stats.original_samples*100):.1f}%")
        print("="*50)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Clean JSON dataset for text summarization training"
    )
    parser.add_argument(
        '--input', '-i',
        type=str,
        required=True,
        help='Input JSON/JSONL file path'
    )
    parser.add_argument(
        '--output', '-o',
        type=str,
        required=True,
        help='Output JSON/JSONL file path'
    )
    parser.add_argument(
        '--min-input-length',
        type=int,
        default=50,
        help='Minimum input text length (default: 50)'
    )
    parser.add_argument(
        '--min-result-length',
        type=int,
        default=10,
        help='Minimum result text length (default: 10)'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Validate paths
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        print(f"Error: Input file '{input_path}' does not exist.")
        return 1
    
    if not input_path.suffix.lower() in ['.json', '.jsonl']:
        print(f"Error: Input file must be .json or .jsonl format.")
        return 1
    
    # Create output directory if it doesn't exist
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Initialize cleaner
    cleaner = DatasetCleaner(
        min_input_length=args.min_input_length,
        min_result_length=args.min_result_length
    )
    
    try:
        # Clean dataset
        stats = cleaner.clean_dataset(input_path, output_path, args.verbose)
        
        # Print statistics
        cleaner.print_stats()
        
        print(f"\n✅ Dataset cleaned successfully!")
        print(f"📁 Cleaned dataset saved to: {output_path}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Error during cleaning: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
