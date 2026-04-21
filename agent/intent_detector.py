import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

class IntentDetector:
    def __init__(self, api_key: str = None):
        """
        Initializes the OpenAI SDK. Uses OPENAI_API_KEY from the 
        environment if api_key is None.
        """
        self.client = OpenAI(api_key=api_key)
        
    def detect_intent(self, message: str) -> dict:
        """
        Classifies user message into intents and dynamically extracts entities.
        Returns a dictionary: {"intent": "class_name", "confidence": 0.95, "entities": {"name": "...", "email": "..."}}
        """
        system_prompt = (
            "You are an intent detection and entity extraction classifier for an AI agent called AutoStream.\n\n"
            "Step 1: Classify the user's message into ONE of four categories:\n"
            "1. 'casual_greeting'\n"
            "2. 'product_inquiry'\n"
            "3. 'high_intent_lead' (user explicitly wants to buy, subscribe, or talk to sales)\n"
            "4. 'provide_information' (user is providing contact info or platform details)\n\n"
            "Step 2: Evaluate your confidence in this classification as a float from 0.0 to 1.0.\n\n"
            "Step 3: Extract any of the following entities if present in the text: 'name', 'email', 'platform' (like Youtube, Twitch, etc.). "
            "If an entity is not mentioned, omit it from the dictionary entirely.\n\n"
            "Return ONLY a valid JSON object matching this schema. Example:\n"
            "{\"intent\": \"provide_information\", \"confidence\": 0.99, \"entities\": {\"name\": \"Karthik\", \"email\": \"test@test.com\", \"platform\": \"YouTube\"}}"
        )
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                temperature=0.0,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                response_format={"type": "json_object"}
            )
            
            text = response.choices[0].message.content.strip()
            parsed = json.loads(text)
            
            if "intent" not in parsed:
                parsed["intent"] = "product_inquiry"
            if "confidence" not in parsed:
                parsed["confidence"] = 0.5
            if "entities" not in parsed:
                parsed["entities"] = {}
                
            return parsed
        except Exception as e:
            return {"intent": "product_inquiry", "confidence": 0.0, "entities": {}}
