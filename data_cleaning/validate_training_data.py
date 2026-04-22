# data_cleaning/validate_training_data.py
"""
Validate the training data to ensure quality
"""

import json
import os


def load_latest_training_data():
    """Load most recent training data"""
    import glob
    json_files = glob.glob('training_data_simple_*.json')
    
    if not json_files:
        print("❌ No training data found!")
        return None
    
    latest_file = max(json_files, key=os.path.getmtime)
    print(f"📂 Loading: {latest_file}")
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


def validate_data(data):
    """Perform validation checks"""
    print("\n" + "="*70)
    print("TRAINING DATA VALIDATION")
    print("="*70)
    
    print(f"\n✅ BASIC CHECKS")
    print("-"*70)
    print(f"Total examples: {len(data)}")
    
    # Check structure
    required_fields = ['instruction', 'output']
    
    missing_fields = 0
    empty_instructions = 0
    empty_outputs = 0
    
    for item in data:
        # Check required fields exist
        for field in required_fields:
            if field not in item:
                missing_fields += 1
        
        # Check not empty
        if not item.get('instruction', '').strip():
            empty_instructions += 1
        if not item.get('output', '').strip():
            empty_outputs += 1
    
    print(f"Missing required fields: {missing_fields}")
    print(f"Empty instructions: {empty_instructions}")
    print(f"Empty outputs: {empty_outputs}")
    
    if missing_fields > 0 or empty_instructions > 0 or empty_outputs > 0:
        print("⚠️  WARNING: Some examples have issues!")
    else:
        print("✅ All examples have required fields")
    
    # Length analysis
    print(f"\n📏 LENGTH ANALYSIS")
    print("-"*70)
    
    instruction_lengths = [len(item['instruction']) for item in data]
    output_lengths = [len(item['output']) for item in data]
    
    print(f"Instruction lengths:")
    print(f"  - Min: {min(instruction_lengths)}")
    print(f"  - Max: {max(instruction_lengths)}")
    print(f"  - Average: {sum(instruction_lengths) / len(instruction_lengths):.0f}")
    
    print(f"\nOutput (code) lengths:")
    print(f"  - Min: {min(output_lengths)}")
    print(f"  - Max: {max(output_lengths)}")
    print(f"  - Average: {sum(output_lengths) / len(output_lengths):.0f}")
    
    # Quality checks
    print(f"\n🔍 QUALITY CHECKS")
    print("-"*70)
    
    # Check for code in outputs
    has_code_indicators = 0
    for item in data:
        output = item['output']
        if any(keyword in output for keyword in ['class ', 'def ', 'import', 'from ']):
            has_code_indicators += 1
    
    print(f"Outputs with code indicators: {has_code_indicators}/{len(data)}")
    
    # Check for variety in instructions
    unique_instructions = len(set(item['instruction'] for item in data))
    print(f"Unique instructions: {unique_instructions}/{len(data)}")
    print(f"Variety ratio: {unique_instructions / len(data):.2%}")
    
    # Sample examples
    print(f"\n📋 SAMPLE EXAMPLES")
    print("-"*70)
    
    import random
    samples = random.sample(data, min(3, len(data)))
    
    for i, sample in enumerate(samples, 1):
        print(f"\nExample {i}:")
        print(f"Instruction: {sample['instruction'][:100]}...")
        print(f"Output length: {len(sample['output'])} chars")
        print(f"Output preview: {sample['output'][:80]}...")
    
    print("\n" + "="*70)
    print("VALIDATION COMPLETE")
    print("="*70)
    
    if missing_fields == 0 and empty_instructions == 0 and empty_outputs == 0:
        print("✅ Data is ready for training!")
    else:
        print("⚠️  Data has some issues - review warnings above")


def main():
    """Main function"""
    print("\n" + "="*70)
    print("Training Data Validator")
    print("="*70)
    
    data = load_latest_training_data()
    if not data:
        return
    
    validate_data(data)


if __name__ == "__main__":
    main()