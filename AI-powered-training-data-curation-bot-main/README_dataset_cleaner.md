# Dataset Cleaner for Text Summarization Training

## Overview

This Python script cleans noisy JSON datasets intended for text summarization model training. It removes web scraping artifacts, filters low-quality samples, and standardizes the data format.

## Features

### Input Text Cleaning
- ✅ Removes page numbers (e.g., "Page 1:", "Page 2:")
- ✅ Removes unwanted symbols (■, ---, \u0007, tabs)
- ✅ Removes URLs and timestamps
- ✅ Removes repetitive headers/footers
- ✅ Normalizes whitespace
- ✅ Filters out broken/incomplete sentences

### Result Text Cleaning
- ✅ Removes repetitive introductory phrases
- ✅ Filters out noisy result indicators
- ✅ Keeps only actual summary content
- ✅ Normalizes formatting

### Quality Filtering
- ✅ Removes samples with noisy web markup
- ✅ Filters out too short texts
- ✅ Ensures meaningful content in both fields
- ✅ Maintains data consistency

## Usage

### Basic Usage
```bash
python clean_summarization_dataset.py --input your_dataset.json --output cleaned_dataset.json
```

### Advanced Usage
```bash
python clean_summarization_dataset.py \
    --input your_dataset.json \
    --output cleaned_dataset.json \
    --min-input-length 100 \
    --min-result-length 20 \
    --verbose
```

### Parameters

- `--input, -i`: Input JSON/JSONL file path (required)
- `--output, -o`: Output JSON/JSONL file path (required)
- `--min-input-length`: Minimum input text length (default: 50)
- `--min-result-length`: Minimum result text length (default: 10)
- `--verbose, -v`: Enable verbose logging

### Supported Formats

- **JSON**: Standard JSON array or object with `data` key
- **JSONL**: Line-delimited JSON format

## Example

### Before Cleaning
```json
{
  "Input": "Page 1: ML Basics\t■\n\nMachine learning is... ---\n\nPage 2: These algorithms...\n\nhttps://example.com 10:30 AM",
  "Result": "Here is a highly accurate, dense, and insightful summary of the machine learning basics content. Machine learning is..."
}
```

### After Cleaning
```json
{
  "Input": "Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn from data. These algorithms improve automatically through experience. Machine learning applications include image recognition, natural language processing, and predictive analytics.",
  "Result": "Machine learning is an AI subset that uses algorithms to learn from data and improve through experience, with applications in image recognition, NLP, and predictive analytics."
}
```

## Statistics Output

The script provides detailed cleaning statistics:

```
==================================================
DATASET CLEANING STATISTICS
==================================================
Original samples:     5
Cleaned samples:     3
Removed (noisy input): 2
Removed (noisy result): 0
Removed (too short):   0
Removed (broken):      0
Retention rate:       60.0%
==================================================
```

## Quality Improvements

### What Gets Removed
- **Page numbers**: "Page 1:", "Page 2:", etc.
- **Symbols**: ■, ---, \u0007, tabs
- **Web artifacts**: URLs, timestamps
- **Repetitive content**: Headers, footers
- **Noise indicators**: "Input contains noisy web markup"
- **Introductory phrases**: "Here is a highly accurate summary..."

### What Gets Preserved
- **Meaningful content**: Core text and summaries
- **Structure**: JSON format with Input/Result fields
- **Quality samples**: Well-formed, useful training data
- **Consistency**: Standardized formatting

## Integration with Training Pipeline

### For Training Data Bot
1. Clean your existing dataset with this script
2. Upload the cleaned dataset to the Training Data Bot
3. Generate additional high-quality samples
4. Combine for comprehensive training data

### Best Practices
- **Backup original data** before cleaning
- **Review cleaning statistics** to understand data loss
- **Adjust thresholds** based on your specific needs
- **Test on a small sample** first
- **Validate cleaned data** quality manually

## Troubleshooting

### Common Issues

**High data removal rate**
- Check if your data has many web artifacts
- Consider lowering minimum length thresholds
- Review the noisy result patterns

**Encoding issues**
- Ensure input files are UTF-8 encoded
- Check for special characters in your data

**Memory issues with large files**
- Process files in chunks
- Use JSONL format for large datasets
- Consider splitting large files

### Customization

You can modify the script to add:
- **Custom cleaning patterns** in `__init__`
- **Additional quality checks** in `clean_sample`
- **Different output formats** in `clean_dataset`
- **Custom statistics** in `CleaningStats`

## Requirements

- Python 3.7+
- Standard library only (no external dependencies)

## License

This script is part of the Training Data Bot project and follows the same license terms.
