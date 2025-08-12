import requests
from typing import List, Tuple
import time
from dataclasses import dataclass
from datetime import datetime

@dataclass
class WhatsAppConfig:
    """WhatsApp Business API configuration"""
    access_token: str
    phone_number_id: str
    version: str = "v17.0"
    
    @property
    def base_url(self) -> str:
        return f"https://graph.facebook.com/{self.version}/{self.phone_number_id}"

class WhatsAppSender:
    def __init__(self, config: WhatsAppConfig):
        self.config = config
        self.headers = {
            "Authorization": f"Bearer {self.config.access_token}",
            "Content-Type": "application/json"
        }
        
    def send_message(self, to_phone: str, template_name: str, template_data: dict) -> dict:
        """Send a message using a template"""
        url = f"{self.config.base_url}/messages"
        
        # Format the phone number (remove spaces and ensure it starts with country code)
        to_phone = to_phone.replace(" ", "")
        if not to_phone.startswith("+"):
            to_phone = f"+{to_phone}"
            
        payload = {
            "messaging_product": "whatsapp",
            "to": to_phone,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": "en"
                },
                "components": [
                    {
                        "type": "body",
                        "parameters": [
                            {"type": "text", "text": value}
                            for value in template_data.values()
                        ]
                    }
                ]
            }
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def send_campaign(self, 
                     contacts: List[Tuple[str, str, str, str]], 
                     template_name: str,
                     delay: int = 5) -> List[dict]:
        """
        Send campaign to a list of contacts
        contacts: List of tuples containing (name, phone, address, email)
        template_name: Name of the approved template to use
        delay: Delay between messages in seconds
        """
        results = []
        
        for name, phone, _, _ in contacts:
            if phone == "No phone":
                continue
                
            template_data = {
                "1": name,  # First variable in template
                # Add more variables as needed based on your template
            }
            
            result = self.send_message(phone, template_name, template_data)
            results.append({
                "phone": phone,
                "name": name,
                "status": "success" if "error" not in result else "failed",
                "details": result
            })
            
            # Respect rate limits
            time.sleep(delay)
            
        return results

class CampaignManager:
    def __init__(self, sender: WhatsAppSender):
        self.sender = sender
        self.campaign_history = []
        
    def start_campaign(self, 
                      contacts: List[Tuple[str, str, str, str]], 
                      template_name: str,
                      campaign_name: str = None) -> dict:
        """Start a new campaign and track its progress"""
        if not campaign_name:
            campaign_name = f"Campaign_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
        results = self.sender.send_campaign(contacts, template_name)
        
        campaign_data = {
            "name": campaign_name,
            "template": template_name,
            "timestamp": datetime.now().isoformat(),
            "total_contacts": len(contacts),
            "messages_sent": len(results),
            "successful": sum(1 for r in results if r["status"] == "success"),
            "failed": sum(1 for r in results if r["status"] == "failed"),
            "details": results
        }
        
        self.campaign_history.append(campaign_data)
        return campaign_data

# Usage Example:
"""
# Initialize with your credentials
config = WhatsAppConfig(
    access_token="your_access_token",
    phone_number_id="your_phone_number_id"
)

sender = WhatsAppSender(config)
campaign_manager = CampaignManager(sender)

# Start a campaign
results = campaign_manager.start_campaign(
    contacts=business_data,
    template_name="your_approved_template_name",
    campaign_name="UAE_Businesses_Campaign"
)
"""
