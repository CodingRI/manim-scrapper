# combine_all_data.py
"""
Combine all scraped data from different sources
Creates unified dataset in JSON, CSV, and TXT formats
"""

import json
import pandas as pd
from datetime import datetime
import os
import glob


class DataCombiner:
    """Combine data from all sources"""
    
    def __init__(self):
        self.combined_data = []
        self.output_dir = 'combined_data'
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def load_json_files(self, pattern):
        """Load all JSON files matching pattern"""
        files = glob.glob(pattern)
        data = []
        
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    content = json.load(f)
                    if isinstance(content, list):
                        data.extend(content)
                    else:
                        data.append(content)
                print(f"  ✓ Loaded: {file} ({len(content)} items)")
            except Exception as e:
                print(f"  ✗ Error loading {file}: {e}")
        
        return data
    
    def normalize_data(self, data, source_type):
        """Normalize data from different sources to common format"""
        normalized = []
        
        for item in data:
            # Create common structure
            normalized_item = {
                'id': item.get('id', len(normalized) + 1),
                'source': source_type,
                'code': item.get('code', ''),
                'title': item.get('title', item.get('class_name', 'Untitled')),
                'description': item.get('description', item.get('readme_context', '')),
                'url': item.get('url', item.get('source_url', item.get('repo_url', ''))),
                'metadata': {},
                'scraped_at': item.get('scraped_at', datetime.now().isoformat())
            }
            
            # Add source-specific metadata
            if source_type == 'documentation':
                normalized_item['metadata'] = {
                    'lines_of_code': item.get('lines_of_code', 0)
                }
            
            elif source_type == 'github':
                normalized_item['metadata'] = {
                    'repository': item.get('repository', ''),
                    'stars': item.get('stars', 0),
                    'file_path': item.get('file_path', ''),
                    'lines_of_code': item.get('lines_of_code', 0)
                }
            
            elif source_type == 'gallery':
                normalized_item['metadata'] = {
                    'category': item.get('category', ''),
                    'media_url': item.get('media_url', ''),
                    'lines_of_code': item.get('lines_of_code', 0)
                }
            
            # Only add if there's actual code
            if normalized_item['code'].strip():
                normalized.append(normalized_item)
        
        return normalized
    
    def combine_all_sources(self):
        """Combine data from all sources"""
        print("="*70)
        print("COMBINING ALL SCRAPED DATA")
        print("="*70)
        
        # Load documentation data
        print("\n📚 Loading documentation data...")
        doc_data = self.load_json_files('scraped_data/*.json')
        doc_normalized = self.normalize_data(doc_data, 'documentation')
        print(f"  Total documentation examples: {len(doc_normalized)}")
        
        # Load GitHub data
        print("\n📦 Loading GitHub data...")
        github_data = self.load_json_files('github_scraper/github_data/*.json')
        github_normalized = self.normalize_data(github_data, 'github')
        print(f"  Total GitHub examples: {len(github_normalized)}")
        
        
        # Load Gallery data
        print("\n🎨 Loading gallery data...")
        gallery_data = self.load_json_files('gallery_scraper/gallery_data/*.json')
        gallery_normalized = self.normalize_data(gallery_data, 'gallery')
        print(f"  Total gallery examples: {len(gallery_normalized)}")
        
        # Combine all
        self.combined_data = (
            doc_normalized +
            github_normalized +
            gallery_normalized
        )
        
        # Reassign IDs
        for i, item in enumerate(self.combined_data, 1):
            item['id'] = i
        
        self.print_statistics()
        self.save_combined_data()
    
    def print_statistics(self):
        """Print combined statistics"""
        print("\n" + "="*70)
        print("COMBINED DATASET STATISTICS")
        print("="*70)
        
        total = len(self.combined_data)
        print(f"Total examples: {total}")
        
        # Count by source
        by_source = {}
        for item in self.combined_data:
            source = item['source']
            by_source[source] = by_source.get(source, 0) + 1
        
        print("\nExamples by source:")
        for source, count in sorted(by_source.items()):
            percentage = (count / total) * 100
            print(f"  - {source}: {count} ({percentage:.1f}%)")
        
        # Total code statistics
        total_code_length = sum(len(item['code']) for item in self.combined_data)
        avg_code_length = total_code_length / total if total > 0 else 0
        
        print(f"\nTotal characters of code: {total_code_length:,}")
        print(f"Average code length: {avg_code_length:.0f} characters")
        
        print("="*70)
    
    def save_combined_data(self):
        """Save combined data in multiple formats"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        print("\n💾 Saving combined data...")
        
        # 1. Save as JSON
        json_file = os.path.join(self.output_dir, f'combined_manim_dataset_{timestamp}.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.combined_data, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Saved JSON: {json_file}")
        
        # 2. Save as CSV
        try:
            csv_file = os.path.join(self.output_dir, f'combined_manim_dataset_{timestamp}.csv')
            
            # Flatten metadata for CSV
            flattened_data = []
            for item in self.combined_data:
                flat_item = {
                    'id': item['id'],
                    'source': item['source'],
                    'title': item['title'],
                    'description': item['description'][:200],  # Truncate for CSV
                    'code': item['code'],
                    'url': item['url'],
                    'scraped_at': item['scraped_at']
                }
                # Add metadata fields
                for key, value in item.get('metadata', {}).items():
                    flat_item[f'meta_{key}'] = value
                
                flattened_data.append(flat_item)
            
            df = pd.DataFrame(flattened_data)
            df.to_csv(csv_file, index=False, encoding='utf-8')
            print(f"  ✓ Saved CSV: {csv_file}")
        except Exception as e:
            print(f"  ✗ Error saving CSV: {e}")
        
        # 3. Save as TXT (human-readable)
        txt_file = os.path.join(self.output_dir, f'combined_manim_dataset_{timestamp}.txt')
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write("COMBINED MANIM DATASET\n")
            f.write("="*70 + "\n\n")
            f.write(f"Generated: {datetime.now()}\n")
            f.write(f"Total examples: {len(self.combined_data)}\n\n")
            f.write("="*70 + "\n\n")
            
            for item in self.combined_data:
                f.write(f"ID: {item['id']}\n")
                f.write(f"Source: {item['source']}\n")
                f.write(f"Title: {item['title']}\n")
                f.write(f"Description: {item['description'][:150]}...\n")
                f.write(f"URL: {item['url']}\n")
                f.write("\nCode:\n")
                f.write("-" * 70 + "\n")
                f.write(item['code'])
                f.write("\n" + "-" * 70 + "\n\n")
                f.write("="*70 + "\n\n")
        
        print(f"  ✓ Saved TXT: {txt_file}")
        
        # 4. Save summary report
        report_file = os.path.join(self.output_dir, f'dataset_report_{timestamp}.txt')
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("COMBINED MANIM DATASET REPORT\n")
            f.write("="*70 + "\n\n")
            f.write(f"Generated: {datetime.now()}\n\n")
            
            f.write("SUMMARY\n")
            f.write("-"*70 + "\n")
            f.write(f"Total examples: {len(self.combined_data)}\n\n")
            
            # By source
            f.write("Examples by source:\n")
            by_source = {}
            for item in self.combined_data:
                source = item['source']
                by_source[source] = by_source.get(source, 0) + 1
            
            for source, count in sorted(by_source.items()):
                f.write(f"  - {source}: {count}\n")
            
            f.write("\n")
            
            # Sample examples
            f.write("SAMPLE EXAMPLES\n")
            f.write("-"*70 + "\n\n")
            
            for source in by_source.keys():
                source_examples = [e for e in self.combined_data if e['source'] == source]
                f.write(f"\n{source.upper()} - Sample (first 3):\n\n")
                
                for ex in source_examples[:3]:
                    f.write(f"  Title: {ex['title']}\n")
                    f.write(f"  Description: {ex['description'][:100]}...\n")
                    f.write(f"  Code preview: {ex['code'][:100]}...\n\n")
        
        print(f"  ✓ Saved report: {report_file}")
        
        # 5. Save a simple version (just code and prompts for training)
        training_file = os.path.join(self.output_dir, f'training_ready_{timestamp}.json')
        training_data = []
        
        for item in self.combined_data:
            training_data.append({
                'prompt': f"Create a Manim animation: {item['title']}. {item['description'][:200]}",
                'code': item['code'],
                'source': item['source']
            })
        
        with open(training_file, 'w', encoding='utf-8') as f:
            json.dump(training_data, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Saved training-ready format: {training_file}")


def main():
    """Main function"""
    print("\n" + "="*70)
    print("Manim Dataset Combiner")
    print("="*70)
    
    combiner = DataCombiner()
    combiner.combine_all_sources()
    
    print("\n✅ DATA COMBINATION COMPLETE!")
    print(f"\nAll combined data is in the 'combined_data' folder:")
    print("  - combined_manim_dataset_*.json (full dataset)")
    print("  - combined_manim_dataset_*.csv (spreadsheet format)")
    print("  - combined_manim_dataset_*.txt (human-readable)")
    print("  - dataset_report_*.txt (summary report)")
    print("  - training_ready_*.json (ready for AI training)")
    print("\n🎉 You now have a complete Manim training dataset!")


if __name__ == "__main__":
    main()