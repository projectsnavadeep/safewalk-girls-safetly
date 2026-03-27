import os
import sys
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.supabase_client import get_supabase_admin
from backend.services.sms_service import send_sms

def diagnose():
    print("--- SafeWalk SMS Diagnostic ---")
    
    # 1. Check contacts
    try:
        supabase = get_supabase_admin()
        res = supabase.table("emergency_contacts").select("*").execute()
        contacts = res.data
        print(f"Found {len(contacts)} total emergency contacts in database.")
        for c in contacts:
            print(f" - Contact: {c.get('contact_name')}, Phone: {c.get('phone_number')}, UserID: {c.get('user_id')}")
    except Exception as e:
        print(f"Error fetching contacts: {e}")

    # 2. Test SMS to a known format if possible
    # We won't send a real SMS to random numbers, but we can check if the service is configured.
    from backend.config import Config
    print(f"Twilio SID: {Config.TWILIO_ACCOUNT_SID[:5]}...")
    print(f"Twilio Phone: {Config.TWILIO_PHONE_NUMBER}")
    print(f"Twilio Msg Service SID: {Config.TWILIO_MESSAGING_SERVICE_SID}")

if __name__ == "__main__":
    diagnose()
