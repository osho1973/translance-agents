import groq
from typing import Dict, Optional
from core.config import config
from db.database import db

class TranslatorAgent:
    def __init__(self):
        self.client = groq.Groq(api_key=config.GROQ_API_KEY)
        self.model = "llama-3.3-70b-versatile"
    
    def translate(self, text: str, source_lang: str, target_lang: str, 
                  context: str = None) -> str:
        context_instruction = ""
        if context:
            context_instruction = f"\n\nContext: {context}"
        
        prompt = f"""You are a professional translator. Translate the following text 
from {source_lang} to {target_lang}.{context_instruction}

Rules:
- Maintain the original tone and style
- Adapt idioms naturally
- Keep technical terms accurate
- Preserve formatting

Text to translate:
{text}

Translation:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert translator. Provide only the translation without explanations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=4096
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Translation error: {e}")
            return f"[Translation failed: {e}]"
    
    def detect_language(self, text: str) -> str:
        prompt = f"""Detect the language of this text. Reply with only the language code (e.g., 'en', 'it', 'es').
        
Text: {text[:200]}"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You detect languages. Reply with only the 2-letter language code."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                max_tokens=10
            )
            return response.choices[0].message.content.strip().lower()[:2]
        except:
            return "en"
    
    def improve_translation(self, translation: str, original: str, 
                           source_lang: str, target_lang: str) -> str:
        prompt = f"""Review and improve this translation from {source_lang} to {target_lang}.

Original: {original}

Current translation: {translation}

If the translation is good, return it unchanged. If it needs improvement, provide a better version.
Only return the translation, nothing else."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You review translations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=4096
            )
            return response.choices[0].message.content.strip()
        except:
            return translation
    
    def translate_job(self, job_id: str) -> Optional[Dict]:
        jobs = db.get_jobs()
        job = None
        
        for j in jobs.data:
            if j.get("id") == job_id or j.get("title") == job_id:
                job = j
                break
        
        if not job:
            print(f"Job {job_id} not found")
            return None
        
        if job.get("status") == "TRANSLATED":
            print(f"Job {job_id} already translated")
            return None
        
        original_text = job.get("description", "")
        if not original_text:
            original_text = job.get("title", "")
        
        source_lang = self.detect_language(original_text)
        target_lang = "en" if source_lang == "it" else "it"
        
        translation = self.translate(original_text, source_lang, target_lang)
        improved = self.improve_translation(translation, original_text, source_lang, target_lang)
        
        db.save_translation({
            "job_id": job.get("id"),
            "original_text": original_text,
            "translated_text": improved,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "status": "READY"
        })
        
        db.update_job(job.get("id"), {"status": "TRANSLATED"})
        
        return {
            "original": original_text,
            "translation": improved,
            "source_lang": source_lang,
            "target_lang": target_lang
        }
    
    def run_pending_jobs(self):
        jobs = db.get_jobs(status="NEW")
        results = []
        
        for job in jobs.data[:10]:
            result = self.translate_job(job.get("id"))
            if result:
                results.append(result)
        
        return results

if __name__ == "__main__":
    agent = TranslatorAgent()
    agent.run_pending_jobs()
