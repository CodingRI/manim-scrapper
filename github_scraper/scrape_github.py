# github_scraper/scrape_github.py
"""
GitHub Repository Scraper for Manim Code
Searches GitHub for Manim projects and extracts code examples
"""

import requests
import base64
import json
import time
from datetime import datetime
import os
import sys

# Add parent directory to path to import api_keys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from api_keys import GITHUB_TOKEN


class GitHubManimScraper:
    """Scraper for Manim code from GitHub repositories"""
    
    def __init__(self):
        self.token = GITHUB_TOKEN
        self.headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        self.base_url = 'https://api.github.com'
        self.data = []
        
        # Create output directory
        self.output_dir = 'github_data'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def search_repositories(self, max_repos=30):
        """Search for repositories containing Manim code"""
        print("\n🔍 Searching for Manim repositories on GitHub...")
        
        repos = []
        page = 1
        per_page = 30
        
        while len(repos) < max_repos:
            url = f"{self.base_url}/search/repositories"
            params = {
                'q': 'manim language:python stars:>5',  # Only repos with 5+ stars
                'sort': 'stars',
                'order': 'desc',
                'per_page': min(per_page, max_repos - len(repos)),
                'page': page
            }
            
            try:
                response = requests.get(url, headers=self.headers, params=params)
                
                if response.status_code == 403:
                    print("  ⚠️  Rate limit reached. Waiting 60 seconds...")
                    time.sleep(60)
                    continue
                
                if response.status_code != 200:
                    print(f"  ✗ Error: {response.status_code}")
                    break
                
                data = response.json()
                new_repos = data.get('items', [])
                
                if not new_repos:
                    break
                
                repos.extend(new_repos)
                print(f"  Found {len(repos)} repositories so far...")
                
                page += 1
                time.sleep(2)  # Be respectful to GitHub API
                
            except Exception as e:
                print(f"  ✗ Error searching repos: {e}")
                break
        
        print(f"✓ Found {len(repos)} repositories total")
        return repos[:max_repos]
    
    def get_file_content(self, repo_full_name, file_path):
        """Get content of a specific file from GitHub"""
        url = f"{self.base_url}/repos/{repo_full_name}/contents/{file_path}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'content' in data:
                    # Decode base64 content
                    content = base64.b64decode(data['content']).decode('utf-8')
                    return content
            
        except Exception as e:
            pass  # Silently skip errors for individual files
        
        return None
    
    def search_python_files_in_repo(self, repo_full_name):
        """Search for Python files with Manim imports in a repo"""
        url = f"{self.base_url}/search/code"
        params = {
            'q': f'from manim import repo:{repo_full_name} extension:py',
            'per_page': 10  # Limit to 10 files per repo
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                items = response.json().get('items', [])
                return items
            
            if response.status_code == 403:
                print("    ⚠️  Rate limit hit, waiting...")
                time.sleep(60)
                
        except Exception as e:
            pass
        
        return []
    
    def extract_scene_classes(self, code):
        """Extract Manim Scene classes from code"""
        import re
        
        # Pattern to find classes that inherit from Scene
        pattern = r'class\s+(\w+)\s*\([^)]*Scene[^)]*\):.*?(?=\nclass\s|\Z)'
        matches = re.finditer(pattern, code, re.DOTALL)
        
        scenes = []
        for match in matches:
            class_def = match.group(0)
            class_name = match.group(1)
            
            # Only keep if it has a construct method
            if 'def construct' in class_def:
                scenes.append({
                    'class_name': class_name,
                    'code': class_def.strip()
                })
        
        return scenes
    
    def scrape_repository(self, repo):
        """Scrape all Manim code from a single repository"""
        repo_name = repo['full_name']
        print(f"\n📦 Scraping: {repo_name}")
        print(f"   ⭐ Stars: {repo['stargazers_count']}")
        
        # Get README for context
        readme = self.get_file_content(repo_name, 'README.md')
        readme_preview = (readme[:300] + '...') if readme and len(readme) > 300 else (readme or '')
        
        # Search for Python files with Manim
        files = self.search_python_files_in_repo(repo_name)
        print(f"   Found {len(files)} Python files with Manim code")
        
        repo_examples = 0
        
        for file_info in files:
            file_path = file_info['path']
            
            # Get file content
            content = self.get_file_content(repo_name, file_path)
            
            if content:
                # Extract Scene classes
                scenes = self.extract_scene_classes(content)
                
                for scene in scenes:
                    example = {
                        'id': len(self.data) + 1,
                        'source': 'github',
                        'repository': repo_name,
                        'file_path': file_path,
                        'class_name': scene['class_name'],
                        'code': scene['code'],
                        'stars': repo['stargazers_count'],
                        'repo_url': repo['html_url'],
                        'file_url': file_info['html_url'],
                        'readme_context': readme_preview,
                        'lines_of_code': scene['code'].count('\n') + 1,
                        'scraped_at': datetime.now().isoformat()
                    }
                    
                    self.data.append(example)
                    repo_examples += 1
            
            time.sleep(1)  # Rate limiting
        
        print(f"   ✓ Extracted {repo_examples} examples from this repo")
        return repo_examples
    
    def scrape_all(self, max_repos=20):
        """Main scraping function"""
        print("="*70)
        print("GITHUB MANIM SCRAPER")
        print("="*70)
        
        # Search for repositories
        repos = self.search_repositories(max_repos=max_repos)
        
        if not repos:
            print("✗ No repositories found!")
            return
        
        print(f"\n📊 Scraping {len(repos)} repositories...")
        
        # Scrape each repository
        from tqdm import tqdm
        for repo in tqdm(repos, desc="Scraping repos"):
            self.scrape_repository(repo)
            time.sleep(2)  # Be polite
        
        self.print_statistics()
        self.save_data()
    
    def print_statistics(self):
        """Print scraping statistics"""
        print("\n" + "="*70)
        print("STATISTICS")
        print("="*70)
        print(f"Total examples scraped: {len(self.data)}")
        
        if self.data:
            total_lines = sum(ex['lines_of_code'] for ex in self.data)
            avg_lines = total_lines / len(self.data)
            total_stars = sum(ex['stars'] for ex in self.data)
            
            print(f"Total lines of code: {total_lines}")
            print(f"Average lines per example: {avg_lines:.1f}")
            print(f"Total stars (all repos): {total_stars}")
        
        print("="*70)
    
    def save_data(self):
        """Save scraped data"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save as JSON
        json_file = os.path.join(self.output_dir, f'github_data_{timestamp}.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Saved JSON: {json_file}")
        
        # Save as CSV
        try:
            import pandas as pd
            csv_file = os.path.join(self.output_dir, f'github_data_{timestamp}.csv')
            df = pd.DataFrame(self.data)
            df.to_csv(csv_file, index=False, encoding='utf-8')
            print(f"✓ Saved CSV: {csv_file}")
        except Exception as e:
            print(f"  (Could not save CSV: {e})")
        
        # Save summary
        summary_file = os.path.join(self.output_dir, f'summary_{timestamp}.txt')
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("GITHUB SCRAPING SUMMARY\n")
            f.write("="*50 + "\n\n")
            f.write(f"Scraped at: {datetime.now()}\n")
            f.write(f"Total examples: {len(self.data)}\n\n")
            f.write("Repositories scraped:\n")
            
            repos = {}
            for ex in self.data:
                repo = ex['repository']
                if repo not in repos:
                    repos[repo] = {'count': 0, 'stars': ex['stars']}
                repos[repo]['count'] += 1
            
            for repo, info in sorted(repos.items(), key=lambda x: x[1]['stars'], reverse=True):
                f.write(f"  - {repo} ({info['count']} examples, {info['stars']} stars)\n")
        
        print(f"✓ Saved summary: {summary_file}")


def main():
    """Main function"""
    print("\n" + "="*70)
    print("GitHub Manim Code Scraper")
    print("="*70)
    
    # Check if API token is set
    if not GITHUB_TOKEN or GITHUB_TOKEN == "paste_your_github_token_here":
        print("\n❌ ERROR: GitHub token not set!")
        print("Please edit api_keys.py and add your GitHub token.")
        print("See instructions in the tutorial for getting a token.")
        return
    
    scraper = GitHubManimScraper()
    scraper.scrape_all(max_repos=20)
    
    print("\n✅ GITHUB SCRAPING COMPLETE!")
    print("Check the 'github_data' folder for your results")


if __name__ == "__main__":
    main()