# data_cleaning/advanced_clean.py
"""
Advanced cleaning with strict validation
Removes CLI commands, snippets, and keeps only real Manim scenes
"""

import json
import re
from datetime import datetime
import os
from difflib import SequenceMatcher


class AdvancedCleaner:
    """Advanced cleaning with strict validation"""
    
    def __init__(self):
        self.data = []
        self.removed = {
            'cli_commands': [],
            'installation_cmds': [],
            'config_files': [],
            'snippets': [],
            'too_short': [],
            'too_long': [],
            'no_construct': [],
            'duplicates': []
        }
    
    def load_dataset(self):
        """Load the combined dataset"""
        parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        combined_dir = os.path.join(parent_dir, 'combined_data')
        
        import glob
        json_files = glob.glob(os.path.join(combined_dir, 'combined_manim_dataset_*.json'))
        
        if not json_files:
            print("❌ No combined dataset found!")
            return False
        
        latest_file = max(json_files, key=os.path.getmtime)
        print(f"📂 Loading: {os.path.basename(latest_file)}")
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        print(f"✓ Loaded {len(self.data)} examples")
        return True
    
    def is_cli_command(self, code):
        """Check if code is a CLI command (not actual Python code)"""
        code_stripped = code.strip().lower()
        
        # CLI command patterns
        cli_patterns = [
            'manim render',
            'manim -',
            'pytest ',
            'python -m',
            'python ',
            '<file.py>',  # Placeholder in commands
            'scenename'   # Generic placeholder
        ]
        
        for pattern in cli_patterns:
            if pattern in code_stripped:
                return True
        
        return False
    
    def is_installation_command(self, code):
        """Check if code is installation/system command"""
        code_stripped = code.strip().lower()
        
        install_patterns = [
            'pip install',
            'conda install',
            'apt-get',
            'brew install',
            'npm install'
        ]
        
        for pattern in install_patterns:
            if pattern in code_stripped:
                return True
        
        return False
    
    def is_config_file(self, code):
        """Check if code is just configuration"""
        code_stripped = code.strip()
        
        # Config file indicators
        if '[CLI]' in code_stripped:
            return True
        if 'save_as_gif' in code_stripped and len(code_stripped) < 100:
            return True
        
        return False
    
    def is_snippet_not_scene(self, code):
        """Check if code is just a snippet, not a complete scene"""
        
        # Must have 'class' keyword
        if 'class ' not in code:
            return True
        
        # Must have Scene inheritance
        if 'Scene' not in code:
            return True
        
        # Must have construct method
        if 'def construct' not in code:
            return True
        
        # Must have at least some Manim operations
        manim_operations = [
            'self.play',
            'self.add(',
            'self.wait',
            'Create(',
            'FadeIn',
            'Transform'
        ]
        
        has_operations = any(op in code for op in manim_operations)
        if not has_operations:
            return True
        
        return False
    
    def filter_by_type(self):
        """Remove non-code examples"""
        print("\n🔍 Filtering out non-code examples...")
        
        clean_data = []
        
        for item in self.data:
            code = item['code']
            
            # Check if it's CLI command
            if self.is_cli_command(code):
                self.removed['cli_commands'].append(item)
                continue
            
            # Check if it's installation command
            if self.is_installation_command(code):
                self.removed['installation_cmds'].append(item)
                continue
            
            # Check if it's config file
            if self.is_config_file(code):
                self.removed['config_files'].append(item)
                continue
            
            # Check if it's just a snippet
            if self.is_snippet_not_scene(code):
                self.removed['snippets'].append(item)
                continue
            
            # It's valid code!
            clean_data.append(item)
        
        removed_count = len(self.data) - len(clean_data)
        self.data = clean_data
        
        print(f"  ✓ Removed {removed_count} non-code examples")
        print(f"    - CLI commands: {len(self.removed['cli_commands'])}")
        print(f"    - Installation commands: {len(self.removed['installation_cmds'])}")
        print(f"    - Config files: {len(self.removed['config_files'])}")
        print(f"    - Snippets (not complete scenes): {len(self.removed['snippets'])}")
        print(f"  ✓ Remaining: {len(self.data)} valid examples")
    
    def filter_by_length(self):
        """Remove examples that are too short or too long"""
        print("\n📏 Filtering by length...")
        
        clean_data = []
        
        MIN_LENGTH = 200    # Minimum 200 characters
        MAX_LENGTH = 10000  # Maximum 10,000 characters
        
        for item in self.data:
            code_length = len(item['code'])
            
            if code_length < MIN_LENGTH:
                self.removed['too_short'].append(item)
            elif code_length > MAX_LENGTH:
                self.removed['too_long'].append(item)
            else:
                clean_data.append(item)
        
        self.data = clean_data
        
        print(f"  ✓ Removed {len(self.removed['too_short'])} too short (<{MIN_LENGTH} chars)")
        print(f"  ✓ Removed {len(self.removed['too_long'])} too long (>{MAX_LENGTH} chars)")
        print(f"  ✓ Remaining: {len(self.data)} examples")
    
    def remove_duplicates(self):
        """Remove duplicate or very similar examples"""
        print("\n🔍 Removing duplicates...")
        
        seen_codes = []
        clean_data = []
        
        for item in self.data:
            code = item['code'].strip()
            
            # Check similarity with existing codes
            is_duplicate = False
            for seen_code in seen_codes:
                similarity = SequenceMatcher(None, code, seen_code).ratio()
                if similarity > 0.92:  # 92% similar = duplicate
                    is_duplicate = True
                    break
            
            if is_duplicate:
                self.removed['duplicates'].append(item)
            else:
                seen_codes.append(code)
                clean_data.append(item)
        
        self.data = clean_data
        
        print(f"  ✓ Removed {len(self.removed['duplicates'])} duplicates")
        print(f"  ✓ Remaining: {len(self.data)} unique examples")
    
    def fix_formatting(self):
        """Fix code formatting issues"""
        print("\n🔧 Fixing code formatting...")
        
        fixed_count = 0
        
        for item in self.data:
            code = item['code']
            
            # Remove excessive blank lines
            code = re.sub(r'\n{3,}', '\n\n', code)
            
            # Remove trailing whitespace from each line
            lines = code.split('\n')
            lines = [line.rstrip() for line in lines]
            code = '\n'.join(lines)
            
            # Ensure import at the beginning
            if 'from manim import' not in code and 'import manim' not in code:
                code = 'from manim import *\n\n' + code
                fixed_count += 1
            
            # Strip leading/trailing blank lines
            code = code.strip()
            
            item['code'] = code
        
        print(f"  ✓ Fixed formatting ({fixed_count} needed import addition)")
    
    def add_metadata(self):
        """Add useful metadata to each example"""
        print("\n📝 Adding metadata...")
        
        for item in self.data:
            code = item['code']
            
            # Add statistics
            item['stats'] = {
                'char_count': len(code),
                'line_count': code.count('\n') + 1,
                'has_construct': 'def construct' in code,
                'has_play': 'self.play' in code,
                'has_wait': 'self.wait' in code
            }
            
            # Extract class names
            class_pattern = r'class\s+(\w+)\s*\('
            classes = re.findall(class_pattern, code)
            item['stats']['class_names'] = classes
        
        print(f"  ✓ Added metadata to {len(self.data)} examples")
    
    def clean_all(self):
        """Run complete cleaning pipeline"""
        print("="*70)
        print("ADVANCED DATA CLEANING PIPELINE")
        print("="*70)
        
        if not self.load_dataset():
            return
        
        original_count = len(self.data)
        
        # Step 1: Filter by type (remove CLI, configs, snippets)
        self.filter_by_type()
        
        # Step 2: Filter by length
        self.filter_by_length()
        
        # Step 3: Remove duplicates
        self.remove_duplicates()
        
        # Step 4: Fix formatting
        self.fix_formatting()
        
        # Step 5: Add metadata
        self.add_metadata()
        
        # Print summary
        self.print_summary(original_count)
        
        # Save results
        self.save_cleaned_data()
    
    def print_summary(self, original_count):
        """Print cleaning summary"""
        print("\n" + "="*70)
        print("CLEANING SUMMARY")
        print("="*70)
        print(f"Original examples: {original_count}")
        print(f"Final examples: {len(self.data)}")
        print(f"Total removed: {original_count - len(self.data)}")
        
        print(f"\nBreakdown of removed examples:")
        total_removed = 0
        for category, items in self.removed.items():
            if items:
                print(f"  - {category}: {len(items)}")
                total_removed += len(items)
        
        if len(self.data) > 0:
            avg_length = sum(len(item['code']) for item in self.data) / len(self.data)
            print(f"\nFinal dataset statistics:")
            print(f"  - Average code length: {avg_length:.0f} characters")
            print(f"  - Quality: ✅ All examples are complete Manim scenes")
        
        print("="*70)
    
    def save_cleaned_data(self):
        """Save cleaned dataset"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save cleaned data
        output_file = f'cleaned_dataset_{timestamp}.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Saved cleaned data: {output_file}")
        
        # Save detailed removal report
        report_file = f'cleaning_report_{timestamp}.txt'
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("DETAILED CLEANING REPORT\n")
            f.write("="*70 + "\n\n")
            f.write(f"Cleaned at: {datetime.now()}\n\n")
            
            f.write("REMOVED EXAMPLES BY CATEGORY:\n")
            f.write("-"*70 + "\n\n")
            
            for category, items in self.removed.items():
                if items:
                    f.write(f"\n{category.upper().replace('_', ' ')} ({len(items)} examples):\n\n")
                    for item in items[:10]:  # Show first 10 of each category
                        f.write(f"  ID {item['id']}: {item['title'][:60]}\n")
                        f.write(f"  Code: {item['code'][:100]}...\n\n")
            
            f.write("\n" + "="*70 + "\n")
            f.write("SAMPLE CLEANED EXAMPLES:\n\n")
            
            for item in self.data[:5]:
                f.write(f"ID {item['id']}: {item['title']}\n")
                f.write(f"Source: {item['source']}\n")
                f.write(f"Length: {len(item['code'])} chars\n")
                f.write(f"Stats: {item['stats']}\n")
                f.write(f"Code:\n{item['code'][:300]}...\n")
                f.write("-"*70 + "\n\n")
        
        print(f"✓ Saved detailed report: {report_file}")


def main():
    """Main function"""
    cleaner = AdvancedCleaner()
    cleaner.clean_all()
    
    print("\n✅ ADVANCED CLEANING COMPLETE!")
    print("\nNext step: Run format_for_training.py")


if __name__ == "__main__":
    main()