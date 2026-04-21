def mock_lead_capture(name: str, email: str, platform: str):
    """
    Simulates sending lead capture information to an external system or CRM.
    """
    print(f"[Lead Captured] Successfully saved lead:")
    print(f" - Name: {name}")
    print(f" - Email: {email}")
    print(f" - Platform: {platform}")

class LeadCollector:
    def __init__(self):
        self.collected_data = {
            "name": None,
            "email": None,
            "platform": None
        }
        
    def update_field(self, field: str, value: str):
        if field in self.collected_data:
            self.collected_data[field] = value
            
    def is_complete(self) -> bool:
        return all(value is not None and str(value).strip() != "" for value in self.collected_data.values())
        
    def get_missing_fields(self) -> list:
        return [field for field, value in self.collected_data.items() if value is None or str(value).strip() == ""]
    
    def process_lead(self) -> bool:
        if self.is_complete():
            mock_lead_capture(
                self.collected_data["name"],
                self.collected_data["email"],
                self.collected_data["platform"]
            )
            return True
        return False
