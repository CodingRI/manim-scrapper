# gallery_scraper/scrape_gallery.py
"""
Manim Example Gallery Scraper
Scrapes official examples from Manim documentation gallery
"""

import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import os
import time


class ManimGalleryScraper:
    """Scraper for Manim official example gallery"""
    
    def __init__(self):
        self.gallery_urls = [
            "https://docs.manim.community/en/stable/examples.html",
            "https://docs.manim.community/en/stable/reference.html"
        ]
        self.data = []
        
        # Create output directory
        self.output_dir = 'gallery_data'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def fetch_page(self, url):
        """Fetch a webpage"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response
        except Exception as e:
            print(f"  ✗ Error fetching {url}: {e}")
            return None
    
    def extract_examples_from_page(self, soup, url):
        """Extract examples from a documentation page"""
        examples = []
        
        # Strategy 1: Find div.highlight-python (code blocks)
        code_blocks = soup.find_all('div', class_='highlight-python')
        
        for block in code_blocks:
            # Get the code
            code_tag = block.find('pre')
            if not code_tag:
                continue
            
            code = code_tag.get_text().strip()
            
            # Skip if too short
            if len(code) < 50:
                continue
            
            # Find title/category
            category = "General"
            title = "Example"
            
            # Look for nearby headings
            parent = block.find_parent(['section', 'div'])
            if parent:
                heading = parent.find(['h1', 'h2', 'h3', 'h4'])
                if heading:
                    category = heading.get_text().strip()
            
            # Look for description
            description = ""
            prev_element = block.find_previous(['p', 'div'])
            if prev_element and len(prev_element.get_text()) < 300:
                description = prev_element.get_text().strip()
            
            # Look for associated media (video/image)
            media_url = None
            media = block.find_previous(['video', 'img'])
            if media and media.has_attr('src'):
                media_url = media['src']
                # Make absolute URL
                if media_url.startswith('/'):
                    media_url = 'https://docs.manim.community' + media_url
            
            example = {
                'category': category,
                'title': title,
                'description': description,
                'code': code,
                'media_url': media_url,
                'source_url': url
            }
            
            examples.append(example)
        
        return examples
    
    def scrape_gallery(self):
        """Scrape all gallery pages"""
        print("="*70)
        print("MANIM GALLERY SCRAPER")
        print("="*70)
        
        for url in self.gallery_urls:
            print(f"\n📄 Scraping: {url}")
            
            response = self.fetch_page(url)
            if not response:
                continue
            
            soup = BeautifulSoup(response.content, 'html.parser')
            examples = self.extract_examples_from_page(soup, url)
            
            print(f"  ✓ Found {len(examples)} examples")
            
            # Add to data with metadata
            for i, example in enumerate(examples):
                example['id'] = len(self.data) + 1
                example['source'] = 'gallery'
                example['lines_of_code'] = example['code'].count('\n') + 1
                example['scraped_at'] = datetime.now().isoformat()
                self.data.append(example)
            
            time.sleep(1)  # Be polite
        
        self.print_statistics()
        self.save_data()
    
    def print_statistics(self):
        """Print statistics"""
        print("\n" + "="*70)
        print("STATISTICS")
        print("="*70)
        print(f"Total examples scraped: {len(self.data)}")
        
        if self.data:
            # Count by category
            categories = {}
            for ex in self.data:
                cat = ex['category']
                categories[cat] = categories.get(cat, 0) + 1
            
            print(f"Categories found: {len(categories)}")
            for cat, count in sorted(categories.items()):
                print(f"  - {cat}: {count} examples")
            
            total_lines = sum(ex['lines_of_code'] for ex in self.data)
            print(f"Total lines of code: {total_lines}")
        
        print("="*70)
    
    def save_data(self):
        """Save scraped data"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save as JSON
        json_file = os.path.join(self.output_dir, f'gallery_data_{timestamp}.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Saved JSON: {json_file}")
        
        # Save as CSV
        try:
            import pandas as pd
            csv_file = os.path.join(self.output_dir, f'gallery_data_{timestamp}.csv')
            df = pd.DataFrame(self.data)
            df.to_csv(csv_file, index=False, encoding='utf-8')
            print(f"✓ Saved CSV: {csv_file}")
        except Exception as e:
            print(f"  (Could not save CSV: {e})")
        
        # Save summary
        summary_file = os.path.join(self.output_dir, f'summary_{timestamp}.txt')
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("GALLERY SCRAPING SUMMARY\n")
            f.write("="*50 + "\n\n")
            f.write(f"Scraped at: {datetime.now()}\n")
            f.write(f"Total examples: {len(self.data)}\n\n")
            f.write("Examples by category:\n")
            
            categories = {}
            for ex in self.data:
                cat = ex['category']
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(ex['title'])
            
            for cat, titles in sorted(categories.items()):
                f.write(f"\n{cat} ({len(titles)} examples):\n")
                for title in titles[:5]:  # Show first 5
                    f.write(f"  - {title}\n")
        
        print(f"✓ Saved summary: {summary_file}")


def main():
    """Main function"""
    print("\n" + "="*70)
    print("Manim Example Gallery Scraper")
    print("="*70)
    
    scraper = ManimGalleryScraper()
    scraper.scrape_gallery()
    
    print("\n✅ GALLERY SCRAPING COMPLETE!")
    print("Check the 'gallery_data' folder for your results")


if __name__ == "__main__":
    main()