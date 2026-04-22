# data_cleaning/format_for_training.py
"""
Format cleaned data into training-ready format for fine-tuning
Creates instruction-following dataset
"""

import json
import random
from datetime import datetime
import os


class TrainingFormatter:
    """Format data for AI model training"""
    
    def __init__(self):
        self.training_data = []
        self.prompt_templates = self.load_prompt_templates()
    
    def load_prompt_templates(self):
        """Different ways to ask for the same thing (variety)"""
        return {
            'basic': [
                "Create a Manim animation for {title}",
                "Write Manim code to {title}",
                "Generate a Manim scene that {title}",
                "I need Manim code for {title}",
                "Can you create {title} using Manim?"
            ],
            'with_description': [
                "Create a Manim animation: {title}. {description}",
                "Write Manim code for {title}. {description}",
                "I need a Manim scene showing {title}. {description}",
                "Generate Manim code: {title}. Details: {description}",
                "Create an animation in Manim: {title}. {description}"
            ],
            'detailed': [
                "I want to create a mathematical animation using Manim. Specifically, I need {title}. {description}",
                "Can you help me write Manim code? I'm trying to {title}. {description}",
                "I'm working on a Manim project and need to {title}. {description}",
                "Using Manim library, create {title}. Here's what I want: {description}"
            ]
        }
    
    def load_cleaned_data(self):
        """Load the most recent cleaned dataset"""
        import glob
        json_files = glob.glob('cleaned_dataset_*.json')
        
        if not json_files:
            print("❌ No cleaned dataset found!")
            print("Run clean_data.py first!")
            return False
        
        latest_file = max(json_files, key=os.path.getmtime)
        print(f"📂 Loading: {latest_file}")
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        print(f"✓ Loaded {len(self.data)} cleaned examples")
        return True
    
    def clean_title(self, title):
        """Clean up title for use in prompts"""
        title = title.strip()
        
        # Remove common prefixes
        prefixes = ['Create', 'Example:', 'Manim:', 'Scene:', 'class ', 'def ']
        for prefix in prefixes:
            if title.startswith(prefix):
                title = title[len(prefix):].strip()
        
        # Make lowercase for natural language
        if not any(word[0].isupper() for word in title.split()[1:]):
            title = title.lower()
        
        return title
    
    def clean_description(self, description):
        """Clean up description"""
        if not description:
            return ""
        
        description = description.strip()
        
        # Limit length
        if len(description) > 200:
            description = description[:200].strip() + "..."
        
        return description
    
    def generate_instruction(self, item):
        """Generate natural instruction from item"""
        title = self.clean_title(item.get('title', 'an animation'))
        description = self.clean_description(item.get('description', ''))
        
        # Choose template based on available info
        if description and len(description) > 20:
            if random.random() > 0.5:
                template = random.choice(self.prompt_templates['detailed'])
            else:
                template = random.choice(self.prompt_templates['with_description'])
        else:
            template = random.choice(self.prompt_templates['basic'])
        
        # Fill in template
        instruction = template.format(title=title, description=description)
        
        return instruction
    
    def create_training_example(self, item):
        """Convert cleaned item to training format"""
        
        instruction = self.generate_instruction(item)
        code = item['code']
        
        # Format 1: Simple instruction-response
        simple_format = {
            'instruction': instruction,
            'output': code,
            'metadata': {
                'source': item['source'],
                'stats': item.get('stats', {})
            }
        }
        
        # Format 2: Conversational (like ChatGPT)
        conversational_format = {
            'messages': [
                {
                    'role': 'user',
                    'content': instruction
                },
                {
                    'role': 'assistant',
                    'content': code
                }
            ],
            'metadata': {
                'source': item['source'],
                'stats': item.get('stats', {})
            }
        }
        
        return simple_format, conversational_format
    
    def create_variations(self, item):
        """Create multiple variations of the same example"""
        variations_simple = []
        variations_conversational = []
        
        # Create 2-3 variations with different prompts
        num_variations = random.randint(2, 3)
        
        for _ in range(num_variations):
            simple, conversational = self.create_training_example(item)
            variations_simple.append(simple)
            variations_conversational.append(conversational)
        
        return variations_simple, variations_conversational
    
    def format_all(self):
        """Format all data"""
        print("="*70)
        print("TRAINING DATA FORMATTER")
        print("="*70)
        
        if not self.load_cleaned_data():
            return
        
        print(f"\n🔄 Formatting {len(self.data)} examples...")
        
        simple_format = []
        conversational_format = []
        
        from tqdm import tqdm
        for item in tqdm(self.data, desc="Formatting"):
            # Create variations
            simple_vars, conv_vars = self.create_variations(item)
            simple_format.extend(simple_vars)
            conversational_format.extend(conv_vars)
        
        print(f"\n✓ Created {len(simple_format)} training examples (with variations)")
        
        self.save_formatted_data(simple_format, conversational_format)
        self.create_sample_file(simple_format[:10])
    
    def save_formatted_data(self, simple_format, conversational_format):
        """Save formatted training data"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save simple format (for most fine-tuning)
        simple_file = f'training_data_simple_{timestamp}.json'
        with open(simple_file, 'w', encoding='utf-8') as f:
            json.dump(simple_format, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Saved simple format: {simple_file}")
        
        # Save conversational format (for chat models)
        conv_file = f'training_data_conversational_{timestamp}.json'
        with open(conv_file, 'w', encoding='utf-8') as f:
            json.dump(conversational_format, f, indent=2, ensure_ascii=False)
        print(f"✓ Saved conversational format: {conv_file}")
        
        # Save JSONL format (required by some platforms like OpenAI)
        jsonl_file = f'training_data_{timestamp}.jsonl'
        with open(jsonl_file, 'w', encoding='utf-8') as f:
            for item in simple_format:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
        print(f"✓ Saved JSONL format: {jsonl_file}")
        
        # Save statistics
        stats_file = f'training_stats_{timestamp}.txt'
        with open(stats_file, 'w', encoding='utf-8') as f:
            f.write("TRAINING DATA STATISTICS\n")
            f.write("="*70 + "\n\n")
            f.write(f"Total training examples: {len(simple_format)}\n")
            f.write(f"Original examples: {len(self.data)}\n")
            f.write(f"Variations per example: {len(simple_format) / len(self.data):.1f}\n\n")
            
            # Source distribution
            from collections import Counter
            sources = Counter(item['metadata']['source'] for item in simple_format)
            f.write("Examples by source:\n")
            for source, count in sources.items():
                f.write(f"  - {source}: {count}\n")
            
            f.write("\n" + "="*70 + "\n")
            f.write("SAMPLE INSTRUCTIONS:\n\n")
            for item in simple_format[:10]:
                f.write(f"Instruction: {item['instruction']}\n")
                f.write(f"Output preview: {item['output'][:100]}...\n\n")
        
        print(f"✓ Saved statistics: {stats_file}")
    
    def create_sample_file(self, samples):
        """Create a human-readable sample file"""
        sample_file = 'training_samples_readable.txt'
        
        with open(sample_file, 'w', encoding='utf-8') as f:
            f.write("TRAINING DATA SAMPLES\n")
            f.write("="*70 + "\n\n")
            f.write("Here are 10 random examples from the training dataset\n")
            f.write("to help you understand the format.\n\n")
            f.write("="*70 + "\n\n")
            
            for i, item in enumerate(samples, 1):
                f.write(f"EXAMPLE {i}\n")
                f.write("-"*70 + "\n")
                f.write(f"INSTRUCTION:\n{item['instruction']}\n\n")
                f.write(f"OUTPUT:\n{item['output']}\n\n")
                f.write("="*70 + "\n\n")
        
        print(f"✓ Saved readable samples: {sample_file}")


def main():
    """Main function"""
    formatter = TrainingFormatter()
    formatter.format_all()
    
    print("\n✅ FORMATTING COMPLETE!")
    print("\nYour training data is ready in 3 formats:")
    print("  1. training_data_simple_*.json (standard format)")
    print("  2. training_data_conversational_*.json (chat format)")
    print("  3. training_data_*.jsonl (OpenAI format)")
    print("\nCheck training_samples_readable.txt to see examples!")


if __name__ == "__main__":
    main()