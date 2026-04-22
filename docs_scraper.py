# final_manim_scraper.py
"""
Complete Manim Documentation Scraper
Scrapes code examples from Manim documentation
Saves data in JSON format for AI training
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
import os

class CompleteManimScraper:
    """Professional scraper for Manim documentation"""
    
    def __init__(self, output_dir='scraped_data'):
        self.base_url = "https://docs.manim.community/en/stable/"
        self.visited_urls = set()
        self.data = []
        self.output_dir = output_dir
        
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"✓ Created directory: {output_dir}")
    
    def safe_request(self, url, max_retries=3):
        """Make HTTP request with retry logic"""
        for attempt in range(max_retries):
            try:
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                return response
            except Exception as e:
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                print(f"  ✗ Failed to fetch {url}: {e}")
                return None
    
    def extract_code_with_context(self, soup, url):
        """Extract code examples with surrounding context"""
        examples = []
        
        # Find all code blocks
        code_blocks = soup.find_all('pre')
        
        for block in code_blocks:
            code = block.get_text().strip()
            
            # Skip very short snippets
            if len(code) < 30:
                continue
            
            # Get title/heading
            title = "Untitled"
            heading = block.find_previous(['h1', 'h2', 'h3', 'h4'])
            if heading:
                title = heading.get_text().strip()
            
            # Get description (paragraph before code)
            description = ""
            prev_p = block.find_previous('p')
            if prev_p:
                description = prev_p.get_text().strip()[:200]  # First 200 chars
            
            # Create structured example
            example = {
                'id': len(self.data) + len(examples) + 1,
                'title': title,
                'description': description,
                'code': code,
                'url': url,
                'lines_of_code': code.count('\n') + 1,
                'scraped_at': datetime.now().isoformat()
            }
            
            examples.append(example)
        
        return examples
    
    def get_documentation_links(self, soup, current_url):
        """Find all documentation links on page"""
        links = set()
        
        # Look for links in navigation or content
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            
            # Build full URL
            if href.startswith('/'):
                full_url = 'https://docs.manim.community' + href
            elif href.startswith('http'):
                full_url = href
            elif not href.startswith('#'):
                full_url = current_url.rsplit('/', 1)[0] + '/' + href
            else:
                continue
            
            # Only keep Manim docs URLs
            if full_url.startswith(self.base_url) and full_url not in self.visited_urls:
                # Remove anchor tags
                full_url = full_url.split('#')[0]
                links.add(full_url)
        
        return list(links)
    
    def scrape_page(self, url):
        """Scrape a single page"""
        print(f"\n📄 Scraping: {url.split('/')[-1]}")
        
        response = self.safe_request(url)
        if not response:
            return []
        
        self.visited_urls.add(url)
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract examples
        examples = self.extract_code_with_context(soup, url)
        self.data.extend(examples)
        
        print(f"  ✓ Found {len(examples)} code examples")
        
        # Find more pages to scrape
        links = self.get_documentation_links(soup, url)
        
        return links
    
    def scrape_all(self, max_pages=50):
        """Scrape multiple pages"""
        print("="*70)
        print("COMPLETE MANIM DOCUMENTATION SCRAPER")
        print("="*70)
        print(f"Max pages to scrape: {max_pages}")
        print(f"Output directory: {self.output_dir}")
        print("="*70)
        
        # Starting URLs
        to_visit = [
            self.base_url + "examples.html",
            self.base_url + "reference.html",
            self.base_url + "tutorials/index.html"
        ]
        
        pages_scraped = 0
        
        while to_visit and pages_scraped < max_pages:
            url = to_visit.pop(0)
            
            if url in self.visited_urls:
                continue
            
            # Scrape this page
            new_links = self.scrape_page(url)
            to_visit.extend(new_links)
            
            pages_scraped += 1
            
            # Be polite to server
            time.sleep(1)
        
        self.print_statistics()
        self.save_all_data()
    
    def print_statistics(self):
        """Print scraping statistics"""
        print("\n" + "="*70)
        print("SCRAPING STATISTICS")
        print("="*70)
        print(f"Pages scraped: {len(self.visited_urls)}")
        print(f"Code examples found: {len(self.data)}")
        
        if self.data:
            total_lines = sum(ex['lines_of_code'] for ex in self.data)
            avg_lines = total_lines / len(self.data)
            print(f"Total lines of code: {total_lines}")
            print(f"Average lines per example: {avg_lines:.1f}")
        
        print("="*70)
    
    def save_all_data(self):
        """Save data in multiple formats"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save as JSON
        json_file = os.path.join(self.output_dir, f'manim_data_{timestamp}.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Saved JSON: {json_file}")
        
        # Also save as CSV for easy viewing
        csv_file = os.path.join(self.output_dir, f'manim_data_{timestamp}.csv')
        try:
            import csv
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                if self.data:
                    writer = csv.DictWriter(f, fieldnames=self.data[0].keys())
                    writer.writeheader()
                    writer.writerows(self.data)
            print(f"✓ Saved CSV: {csv_file}")
        except Exception as e:
            print(f"  (Could not save CSV: {e})")
        
        # Save a summary
        summary_file = os.path.join(self.output_dir, f'summary_{timestamp}.txt')
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("MANIM SCRAPING SUMMARY\n")
            f.write("="*50 + "\n\n")
            f.write(f"Scraped at: {datetime.now()}\n")
            f.write(f"Pages scraped: {len(self.visited_urls)}\n")
            f.write(f"Examples found: {len(self.data)}\n\n")
            f.write("URLs visited:\n")
            for url in sorted(self.visited_urls):
                f.write(f"  - {url}\n")
        print(f"✓ Saved summary: {summary_file}")

def main():
    """Main function to run the scraper"""
    # Create and run scraper
    scraper = CompleteManimScraper(output_dir='scraped_data')
    scraper.scrape_all(max_pages=30)
    
    print("\n✅ SCRAPING COMPLETE!")
    print(f"Check the 'scraped_data' folder for your results")

if __name__ == "__main__":
    main()