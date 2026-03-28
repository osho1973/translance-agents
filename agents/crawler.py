import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import re
from datetime import datetime
from db.database import db
from core.config import config

class CrawlerAgent:
    def __init__(self):
        self.platforms = ["upwork", "fiverr", "freelancer", "web"]
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    
    def search_upwork(self, keywords: List[str]) -> List[Dict]:
        jobs = []
        for keyword in keywords:
            try:
                url = f"https://www.upwork.com/search/jobs/?q=translation+{keyword}&sort=recency"
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                
                job_cards = soup.find_all('section', class_='job-tile')
                for card in job_cards[:10]:
                    job = self._parse_upwork_job(card)
                    if job:
                        jobs.append(job)
            except Exception as e:
                print(f"Upwork error: {e}")
        
        return jobs
    
    def search_fiverr(self, keywords: List[str]) -> List[Dict]:
        jobs = []
        for keyword in keywords:
            try:
                url = f"https://www.fiverr.com/search/gigs?query=translation+{keyword}"
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                
                gigs = soup.find_all('div', class_='gig-card-layout')
                for gig in gigs[:10]:
                    job = self._parse_fiverr_gig(gig)
                    if job:
                        jobs.append(job)
            except Exception as e:
                print(f"Fiverr error: {e}")
        
        return jobs
    
    def search_generic(self, query: str) -> List[Dict]:
        jobs = []
        try:
            url = f"https://www.google.com/search?q=translation+{query}+job+freelance"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for result in soup.find_all('div', class_='g')[:15]:
                job = self._parse_google_result(result)
                if job:
                    jobs.append(job)
        except Exception as e:
            print(f"Generic search error: {e}")
        
        return jobs
    
    def _parse_upwork_job(self, card) -> Dict:
        try:
            title = card.find('h3', class_='job-title').text.strip()
            link = "https://www.upwork.com" + card.find('a')['href']
            desc_elem = card.find('p', class_='job-description')
            description = desc_elem.text.strip() if desc_elem else ""
            
            budget_elem = card.find('span', class_='job-budget')
            budget = self._extract_budget(budget_elem.text if budget_elem else "")
            
            return {
                "title": title,
                "description": description,
                "source": "upwork",
                "url": link,
                "budget": budget,
                "status": "NEW",
                "created_at": datetime.now().isoformat()
            }
        except:
            return None
    
    def _parse_fiverr_gig(self, gig) -> Dict:
        try:
            title_elem = gig.find('h4', class_='gig-title')
            title = title_elem.text.strip() if title_elem else "Fiverr Translation"
            
            link = "https://www.fiverr.com" + gig.find('a')['href']
            
            price_elem = gig.find('span', class_='price')
            budget = self._extract_budget(price_elem.text if price_elem else "")
            
            return {
                "title": title,
                "description": f"Fiverr gig: {title}",
                "source": "fiverr",
                "url": link,
                "budget": budget if budget else 10,
                "status": "NEW",
                "created_at": datetime.now().isoformat()
            }
        except:
            return None
    
    def _parse_google_result(self, result) -> Dict:
        try:
            link_elem = result.find('a')
            if not link_elem:
                return None
            
            title_elem = result.find('h3')
            title = title_elem.text.strip() if title_elem else "Translation Job"
            
            snippet_elem = result.find('div', class_='VwiC3b')
            description = snippet_elem.text.strip() if snippet_elem else ""
            
            url = link_elem['href']
            
            return {
                "title": title,
                "description": description[:500],
                "source": "web",
                "url": url,
                "budget": 0,
                "status": "NEW",
                "created_at": datetime.now().isoformat()
            }
        except:
            return None
    
    def _extract_budget(self, text: str) -> float:
        match = re.search(r'\$?(\d+(?:,\d{3})*(?:\.\d{2})?)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0
    
    def run(self, keywords: List[str] = None):
        if keywords is None:
            keywords = ["italian", "english", "spanish"]
        
        all_jobs = []
        
        print("[CRAWLER] Searching Upwork...")
        all_jobs.extend(self.search_upwork(keywords))
        
        print("[CRAWLER] Searching Fiverr...")
        all_jobs.extend(self.search_fiverr(keywords))
        
        print("[CRAWLER] Searching web...")
        for kw in keywords:
            all_jobs.extend(self.search_generic(kw))
        
        print(f"[CRAWLER] Found {len(all_jobs)} jobs")
        
        for job in all_jobs:
            try:
                db.save_job(job)
            except Exception as e:
                print(f"Error saving job: {e}")
        
        try:
            db.save_crawl_result({
                "platforms": self.platforms,
                "keywords": keywords,
                "jobs_found": len(all_jobs),
                "timestamp": datetime.now().isoformat()
            })
        except:
            pass
        
        return all_jobs

if __name__ == "__main__":
    agent = CrawlerAgent()
    agent.run()
