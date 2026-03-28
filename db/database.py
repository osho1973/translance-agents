from supabase import create_client
from core.config import config

class Database:
    def __init__(self):
        self.client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
    
    def save_job(self, job_data: dict):
        return self.client.table("jobs").insert(job_data).execute()
    
    def get_jobs(self, status: str = None, limit: int = 100):
        query = self.client.table("jobs").select("*")
        if status:
            query = query.eq("status", status)
        return query.order("created_at", desc=True).limit(limit).execute()
    
    def update_job(self, job_id: str, updates: dict):
        return self.client.table("jobs").update(updates).eq("id", job_id).execute()
    
    def save_translation(self, translation_data: dict):
        return self.client.table("translations").insert(translation_data).execute()
    
    def get_translations(self, job_id: str = None):
        query = self.client.table("translations").select("*")
        if job_id:
            query = query.eq("job_id", job_id)
        return query.execute()
    
    def save_payment(self, payment_data: dict):
        return self.client.table("payments").insert(payment_data).execute()
    
    def get_payments(self):
        return self.client.table("payments").select("*").execute()
    
    def save_crawl_result(self, result: dict):
        return self.client.table("crawl_history").insert(result).execute()

db = Database()
