"""
Translance Agents - Main Orchestrator
Finds, translates, and monetizes translation jobs
"""

import time
import schedule
from datetime import datetime
from agents.crawler import CrawlerAgent
from agents.translator import TranslatorAgent
from agents.payment import PaymentAgent
from db.database import db
from core.config import config

class TranslanceOrchestrator:
    def __init__(self):
        self.crawler = CrawlerAgent()
        self.translator = TranslatorAgent()
        self.payment = PaymentAgent()
        self.is_running = False
    
    def print_banner(self):
        print("""
╔═══════════════════════════════════════════╗
║        TRANSLANCE AGENTS v1.0           ║
║   AI-Powered Translation Job Finder      ║
╚═══════════════════════════════════════════╝
        """)
    
    def show_status(self):
        print("\n📊 SYSTEM STATUS")
        print("-" * 40)
        
        jobs = db.get_jobs()
        print(f"Total Jobs: {len(jobs.data)}")
        
        new_jobs = len([j for j in jobs.data if j.get("status") == "NEW"])
        translated = len([j for j in jobs.data if j.get("status") == "TRANSLATED"])
        print(f"  - New: {new_jobs}")
        print(f"  - Translated: {translated}")
        
        earnings = self.payment.get_earnings()
        print(f"\n💰 EARNINGS")
        print(f"  - Total: ${earnings['total']:.2f}")
        print(f"  - Completed: ${earnings['completed']:.2f}")
        print(f"  - Pending: ${earnings['pending']:.2f}")
        
        print("-" * 40)
    
    def run_cycle(self):
        print(f"\n⏰ [{datetime.now().strftime('%H:%M:%S')}] Starting cycle...")
        
        print("\n🔍 [1/3] Running Crawler Agent...")
        jobs_found = self.crawler.run()
        
        print("\n🤖 [2/3] Running Translator Agent...")
        translations = self.translator.run_pending_jobs()
        
        print("\n💳 [3/3] Processing Payments...")
        for job in db.get_jobs(status="TRANSLATED").data:
            self.payment.process_job_payment(job, {})
        
        print("\n✅ Cycle complete!")
        self.show_status()
    
    def run_once(self):
        self.print_banner()
        self.run_cycle()
        print("\n🎉 Test complete!")
    
    def run_scheduler(self):
        self.print_banner()
        
        interval = config.SEARCH_INTERVAL_MINUTES
        print(f"⏰ Scheduler started - running every {interval} minutes")
        
        schedule.every(interval).minutes.do(self.run_cycle)
        
        self.is_running = True
        while self.is_running:
            schedule.run_pending()
            time.sleep(1)
    
    def stop(self):
        self.is_running = False
        print("\n⏹️ Scheduler stopped")

def main():
    import sys
    
    orchestrator = TranslanceOrchestrator()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        orchestrator.run_once()
    else:
        orchestrator.run_scheduler()

if __name__ == "__main__":
    main()
