import stripe
from datetime import datetime
from core.config import config
from db.database import db

class PaymentAgent:
    def __init__(self):
        stripe.api_key = config.STRIPE_SECRET_KEY
    
    def create_payment_intent(self, amount: float, currency: str = "usd",
                              metadata: dict = None) -> dict:
        if not config.STRIPE_SECRET_KEY or config.STRIPE_SECRET_KEY.startswith("sk_test_your"):
            return {
                "id": f"pi_demo_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "client_secret": "demo_secret",
                "amount": int(amount * 100),
                "currency": currency,
                "status": "requires_payment_method",
                "demo": True
            }
        
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),
                currency=currency,
                metadata=metadata or {},
                automatic_payment_methods={"enabled": True}
            )
            
            return {
                "id": intent.id,
                "client_secret": intent.client_secret,
                "amount": amount,
                "currency": currency,
                "status": intent.status
            }
        except Exception as e:
            print(f"Payment intent error: {e}")
            return {"error": str(e)}
    
    def create_invoice(self, items: list, customer_email: str = None) -> dict:
        platform_fee = sum(item.get("amount", 0) for item in items) * (config.PLATFORM_FEE_PERCENT / 100)
        
        invoice_data = {
            "items": items,
            "subtotal": sum(item.get("amount", 0) for item in items),
            "platform_fee": platform_fee,
            "total": sum(item.get("amount", 0) for item in items) - platform_fee,
            "created_at": datetime.now().isoformat()
        }
        
        return invoice_data
    
    def process_job_payment(self, job: dict, translation: dict) -> dict:
        amount = job.get("budget", 50)
        platform_fee = amount * (config.PLATFORM_FEE_PERCENT / 100)
        net_amount = amount - platform_fee
        
        payment_data = {
            "job_id": job.get("id"),
            "amount": amount,
            "platform_fee": platform_fee,
            "net_amount": net_amount,
            "currency": "usd",
            "status": "PENDING",
            "created_at": datetime.now().isoformat()
        }
        
        try:
            intent = self.create_payment_intent(
                amount=amount,
                metadata={"job_id": job.get("id"), "type": "translation"}
            )
            payment_data["stripe_id"] = intent.get("id")
            payment_data["client_secret"] = intent.get("client_secret")
        except:
            payment_data["demo"] = True
        
        db.save_payment(payment_data)
        
        return payment_data
    
    def get_earnings(self) -> dict:
        payments = db.get_payments()
        
        total_earnings = 0
        pending_earnings = 0
        completed_earnings = 0
        
        for p in payments.data:
            if p.get("status") == "COMPLETED":
                completed_earnings += p.get("net_amount", 0)
            elif p.get("status") in ["PENDING", "ESCROW"]:
                pending_earnings += p.get("net_amount", 0)
            total_earnings += p.get("net_amount", 0)
        
        return {
            "total": total_earnings,
            "completed": completed_earnings,
            "pending": pending_earnings,
            "count": len(payments.data)
        }
    
    def generate_receipt(self, payment: dict) -> str:
        receipt = f"""
===================================
TRANSLANCE - PAYMENT RECEIPT
===================================

Payment ID: {payment.get('id', 'N/A')}
Date: {payment.get('created_at', datetime.now().isoformat())}

Job ID: {payment.get('job_id', 'N/A')}

----------------------------------------
Amount:        ${payment.get('amount', 0):.2f}
Platform Fee:  -${payment.get('platform_fee', 0):.2f}
----------------------------------------
NET EARNINGS:  ${payment.get('net_amount', 0):.2f}
===================================
"""
        return receipt

if __name__ == "__main__":
    agent = PaymentAgent()
    print("Earnings:", agent.get_earnings())
