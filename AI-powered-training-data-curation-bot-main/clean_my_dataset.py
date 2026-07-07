#!/usr/bin/env python3
"""
Quick script to clean your specific dataset
"""

from clean_summarization_dataset import DatasetCleaner
from pathlib import Path

def main():
    """Clean your dataset with optimal settings"""
    
    # Update these paths to point to your actual dataset
    input_file = "your_dataset.json"  # Change this to your file path
    output_file = "your_dataset_cleaned.json"  # Change this as needed
    
    # Check if input file exists
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"❌ Error: Input file '{input_file}' not found!")
        print("\n📝 Please update the input_file variable in this script:")
        print(f"   Current: '{input_file}'")
        print(f"   Expected: Path to your JSON dataset")
        print("\n💡 Example usage:")
        print("   input_file = 'data/my_summarization_dataset.json'")
        return
    
    # Initialize cleaner with optimal settings for summarization data
    cleaner = DatasetCleaner(
        min_input_length=100,  # Slightly higher for better quality
        min_result_length=20    # Ensure meaningful summaries
    )
    
    try:
        # Clean the dataset
        print(f"🧹 Cleaning dataset: {input_file}")
        stats = cleaner.clean_dataset(input_path, Path(output_file), verbose=True)
        
        # Print results
        cleaner.print_stats()
        
        print(f"\n✅ Success! Cleaned dataset saved to: {output_file}")
        
        # Show sample of cleaned data
        print("\n📄 Sample of cleaned data:")
        with open(output_file, 'r', encoding='utf-8') as f:
            import json
            data = json.load(f)
            if data and len(data) > 0:
                sample = data[0]
                print(f"Input: {sample['Input'][:200]}...")
                print(f"Result: {sample['Result'][:100]}...")
        
    except Exception as e:
        print(f"❌ Error during cleaning: {e}")

if __name__ == "__main__":
    main()
