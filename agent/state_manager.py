from dataclasses import dataclass, field
from typing import List, Dict, Optional

@dataclass
class ConversationState:
    history: List[Dict[str, str]] = field(default_factory=list)
    current_intent: Optional[str] = None
    
    # Store lead collection progress directly in the state
    lead_data: Dict[str, Optional[str]] = field(default_factory=lambda: {
        "name": None,
        "email": None,
        "platform": None
    })
    
    def add_message(self, role: str, content: str, max_turns: int = 6):
        """
        Adds a message to the history. Retains up to max_turns of conversation.
        A turn is considered one cycle of a user and assistant message, 
        so keeping max_turns means keeping max_turns * 2 messages.
        """
        self.history.append({"role": role, "content": content})
        
        max_messages = max_turns * 2
        if len(self.history) > max_messages:
            # Drop the oldest messages to maintain the rolling window frame
            self.history = self.history[-max_messages:]
            
    def update_intent(self, intent: str):
        self.current_intent = intent
        
    def update_lead_field(self, field_name: str, value: str):
        if field_name in self.lead_data:
            self.lead_data[field_name] = value
            
    def get_missing_lead_fields(self) -> List[str]:
        return [k for k, v in self.lead_data.items() if not v or not str(v).strip()]
        
    def is_lead_complete(self) -> bool:
        return len(self.get_missing_lead_fields()) == 0
