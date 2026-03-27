import os
import sys
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.services.supabase_client import get_supabase_admin

def check_column():
    try:
        supabase = get_supabase_admin()
        # Try to select the column
        res = supabase.table("sos_events").select("tracking_token").limit(1).execute()
        print("SUCCESS: 'tracking_token' column exists.")
        print(f"Data: {res.data}")
    except Exception as e:
        print(f"FAILURE: 'tracking_token' column does NOT exist or error: {e}")

if __name__ == "__main__":
    check_column()
