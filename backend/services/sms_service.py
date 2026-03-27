"""
SafeWalk – SMS Service (Twilio)
Sends SMS alerts to emergency contacts via Twilio API.
"""

try:
    from twilio.rest import Client as TwilioClient
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False

from backend.config import Config


def send_sms(to_number: str, message: str) -> dict:
    """
    Send an SMS message via Twilio.

    Args:
        to_number: Recipient phone number
        message: The SMS message body

    Returns:
        dict with status and message SID or error info
    """
    try:
        # Basic Sanitation: Ensure E.164 format for India specifically if + is missing
        to_number = to_number.strip()
        if not to_number.startswith("+"):
            if len(to_number) == 10 and to_number[0] in "6789":
                to_number = "+91" + to_number
            else:
                 # Generic fallback if no sign is present
                 to_number = "+" + to_number

        if not TWILIO_AVAILABLE:
            return {
                "success": False,
                "error": "Twilio package not installed. Run: pip install twilio"
            }

        # Check for SID + Token + (Phone OR MessagingServiceSid)
        if not all([Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN]):
            return {
                "success": False,
                "error": "Twilio Account SID or Auth Token missing."
            }
        
        if not (Config.TWILIO_PHONE_NUMBER or Config.TWILIO_MESSAGING_SERVICE_SID):
            return {
                "success": False,
                "error": "Twilio Sender not configured. Add TWILIO_PHONE_NUMBER or TWILIO_MESSAGING_SERVICE_SID to .env."
            }

        client = TwilioClient(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)

        print(f"[SMS] Attempting to send to {to_number}...")
        
        # Prepare parameters
        msg_params = {
            "body": message,
            "to": to_number
        }
        
        if Config.TWILIO_MESSAGING_SERVICE_SID:
            msg_params["messaging_service_sid"] = Config.TWILIO_MESSAGING_SERVICE_SID
            print(f"[SMS] Using Messaging Service SID: {Config.TWILIO_MESSAGING_SERVICE_SID}")
        else:
            msg_params["from_"] = Config.TWILIO_PHONE_NUMBER
            print(f"[SMS] Using From Number: {Config.TWILIO_PHONE_NUMBER}")

        sms = client.messages.create(**msg_params)
        print(f"[SMS] Success! SID: {sms.sid}, Status: {sms.status}")

        return {
            "success": True,
            "sid": sms.sid,
            "status": sms.status
        }

    except Exception as e:
        print(f"[SMS] ERROR: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


def build_sos_message(user_name: str, latitude: float, longitude: float, tracking_token: str = None) -> str:
    """
    Build a simple SOS alert with an urgent message and a clickable Google Maps link.
    If tracking_token is provided, adds a link to the live tracking page.
    """
    maps_link = f"https://maps.google.com/?q={latitude},{longitude}"
    
    # Use request context to build base URL if available, otherwise fallback
    # In a real production app, this would be a config variable
    base_url = Config.BASE_URL if hasattr(Config, 'BASE_URL') else "http://localhost:5000"
    
    live_link = ""
    if tracking_token:
        live_link = f"\n🔴 LIVE TRACK: {base_url}/live-track/{tracking_token}"

    return (
        f"🚨 HELP! I AM IN DANGER! 🚨\n"
        f"This is {user_name}. Current location: {maps_link}{live_link}"
    )
