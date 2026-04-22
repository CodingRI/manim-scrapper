# data_cleaning/inspect_data.py
"""
Inspect the combined dataset to understand what we're working with
"""

import json
import pandas as pd
from collections import Counter
import os


def load_dataset():
    """Load the most recent combined dataset"""
    # Go up one directory to find combined_data
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    combined_dir = os.path.join(parent_dir, 'combined_data')
    
    # Find most recent JSON file
    import glob
    json_files = glob.glob(os.path.join(combined_dir, 'combined_manim_dataset_*.json'))
    
    if not json_files:
        print("❌ No combined dataset found!")
        print(f"Looking in: {combined_dir}")
        return None
    
    latest_file = max(json_files, key=os.path.getmtime)
    print(f"📂 Loading: {latest_file}")
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


def inspect_dataset(data):
    """Perform comprehensive inspection"""
    print("\n" + "="*70)
    print("DATASET INSPECTION REPORT")
    print("="*70)
    
    # Basic stats
    print(f"\n📊 BASIC STATISTICS")
    print("-"*70)
    print(f"Total examples: {len(data)}")
    
    # By source
    sources = Counter(item['source'] for item in data)
    print(f"\nExamples by source:")
    for source, count in sources.items():
        percentage = (count / len(data)) * 100
        print(f"  - {source}: {count} ({percentage:.1f}%)")
    
    # Code length analysis
    print(f"\n📏 CODE LENGTH ANALYSIS")
    print("-"*70)
    
    code_lengths = [len(item['code']) for item in data]
    line_counts = [item['code'].count('\n') + 1 for item in data]
    
    print(f"Character count:")
    print(f"  - Min: {min(code_lengths)}")
    print(f"  - Max: {max(code_lengths)}")
    print(f"  - Average: {sum(code_lengths) / len(code_lengths):.0f}")
    print(f"  - Median: {sorted(code_lengths)[len(code_lengths)//2]}")
    
    print(f"\nLine count:")
    print(f"  - Min: {min(line_counts)}")
    print(f"  - Max: {max(line_counts)}")
    print(f"  - Average: {sum(line_counts) / len(line_counts):.0f}")
    
    # Distribution
    print(f"\nCode length distribution:")
    short = sum(1 for l in code_lengths if l < 200)
    medium = sum(1 for l in code_lengths if 200 <= l < 1000)
    long = sum(1 for l in code_lengths if 1000 <= l < 3000)
    very_long = sum(1 for l in code_lengths if l >= 3000)
    
    print(f"  - Very short (<200 chars): {short}")
    print(f"  - Medium (200-1000 chars): {medium}")
    print(f"  - Long (1000-3000 chars): {long}")
    print(f"  - Very long (>3000 chars): {very_long}")
    
    # Quality checks
    print(f"\n🔍 QUALITY CHECKS")
    print("-"*70)
    
    # Check for empty fields
    empty_titles = sum(1 for item in data if not item.get('title', '').strip())
    empty_descriptions = sum(1 for item in data if not item.get('description', '').strip())
    empty_code = sum(1 for item in data if not item.get('code', '').strip())
    
    print(f"Empty fields:")
    print(f"  - Empty titles: {empty_titles}")
    print(f"  - Empty descriptions: {empty_descriptions}")
    print(f"  - Empty code: {empty_code}")
    
    # Check for imports
    has_import = sum(1 for item in data if 'import' in item['code'])
    has_manim_import = sum(1 for item in data if 'from manim import' in item['code'] or 'import manim' in item['code'])
    
    print(f"\nImport statements:")
    print(f"  - Has any import: {has_import}")
    print(f"  - Has Manim import: {has_manim_import}")
    print(f"  - Missing imports: {len(data) - has_import}")
    
    # Check for Scene classes
    has_scene = sum(1 for item in data if 'Scene' in item['code'])
    has_construct = sum(1 for item in data if 'def construct' in item['code'])
    
    print(f"\nManim structure:")
    print(f"  - Contains 'Scene': {has_scene}")
    print(f"  - Contains 'def construct': {has_construct}")
    
    # Sample problematic examples
    print(f"\n⚠️  POTENTIAL ISSUES")
    print("-"*70)
    
    # Very short code
    very_short = [item for item in data if len(item['code']) < 100]
    if very_short:
        print(f"\nVery short examples ({len(very_short)} total):")
        for item in very_short[:3]:
            print(f"  - ID {item['id']}: {item['title'][:50]}")
            print(f"    Code: {item['code'][:80]}...")
    
    # No Scene class
    no_scene = [item for item in data if 'Scene' not in item['code']]
    if no_scene:
        print(f"\nNo Scene class ({len(no_scene)} total):")
        for item in no_scene[:3]:
            print(f"  - ID {item['id']}: {item['title'][:50]}")
    
    # Sample good examples
    print(f"\n✅ SAMPLE GOOD EXAMPLES")
    print("-"*70)
    
    good_examples = [
        item for item in data 
        if len(item['code']) > 200 
        and 'Scene' in item['code'] 
        and 'def construct' in item['code']
    ]
    
    for item in good_examples[:3]:
        print(f"\nID {item['id']}: {item['title']}")
        print(f"Source: {item['source']}")
        print(f"Length: {len(item['code'])} chars, {item['code'].count('\\n') + 1} lines")
        print(f"Code preview: {item['code'][:150]}...")


def save_inspection_report(data):
    """Save detailed inspection to file"""
    output_file = 'inspection_report.txt'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("DATASET INSPECTION REPORT\n")
        f.write("="*70 + "\n\n")
        
        # Write all examples with issues
        f.write("EXAMPLES BY LENGTH:\n\n")
        
        sorted_by_length = sorted(data, key=lambda x: len(x['code']))
        
        f.write("SHORTEST 10 EXAMPLES:\n")
        f.write("-"*70 + "\n")
        for item in sorted_by_length[:10]:
            f.write(f"ID {item['id']}: {item['title']}\n")
            f.write(f"Length: {len(item['code'])} chars\n")
            f.write(f"Code: {item['code']}\n\n")
        
        f.write("\n" + "="*70 + "\n\n")
        f.write("LONGEST 10 EXAMPLES:\n")
        f.write("-"*70 + "\n")
        for item in sorted_by_length[-10:]:
            f.write(f"ID {item['id']}: {item['title']}\n")
            f.write(f"Length: {len(item['code'])} chars\n")
            f.write(f"Code preview: {item['code'][:500]}...\n\n")
    
    print(f"\n💾 Saved detailed report to: {output_file}")


def main():
    """Main function"""
    print("\n" + "="*70)
    print("Dataset Inspection Tool")
    print("="*70)
    
    data = load_dataset()
    if not data:
        return
    
    inspect_dataset(data)
    save_inspection_report(data)
    
    print("\n✅ Inspection complete!")


if __name__ == "__main__":
    main()