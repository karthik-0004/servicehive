import os
import sys
import time
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

load_dotenv()

from agent.intent_detector import IntentDetector
from agent.rag_engine import RAGEngine
from agent.state_manager import ConversationState
from agent.lead_capture import mock_lead_capture

console = Console()

def print_assistant(message: str):
    message = message.replace("**", "")
    console.print(f"\n[bold magenta]🤖 AutoStream Assistant:[/bold magenta] [white]{message}[/white]\n")

def test_full_conversation():
    console.print(Panel.fit("[bold cyan]🧪 Starting AutoStream E2E Test Suite[/bold cyan]", border_style="cyan"))
    
    if not os.environ.get("OPENAI_API_KEY"):
         console.print("[bold red]Test Aborted: OPENAI_API_KEY is not set.[/bold red]")
         return
        
    rag_engine = RAGEngine()
    state = ConversationState()
    intent_detector = IntentDetector()
    
    simulated_inputs = [
        "Hi there!",
        "What is the price of the basic plan?",
        "I'm very interested in the Pro plan, I want to buy it.",
        "My name is G.karthikeyan and my email is karthik@example.com platform: Youtube"
    ]
    
    for turn, user_input in enumerate(simulated_inputs, 1):
        console.print(f"[bold yellow]--- Turn {turn} ---[/bold yellow]")
        console.print(f"[bold green]👤 You:[/bold green] {user_input}")
        time.sleep(1) # slight delay to mimic typing naturally
        
        state.add_message("user", user_input)
        
        intent_result = intent_detector.detect_intent(user_input)
        intent = intent_result.get('intent', 'product_inquiry')
        confidence = intent_result.get('confidence', 0.0)
        entities = intent_result.get('entities', {})
        
        if intent == 'high_intent_lead' and confidence < 0.85:
            intent = 'product_inquiry'
            
        was_in_lead_flow = (state.current_intent == 'high_intent_lead' and not state.is_lead_complete())
        
        if was_in_lead_flow:
            if intent in ['product_inquiry', 'casual_greeting'] and confidence > 0.70 and not entities:
                state.update_intent(intent)
            else:
                intent = 'high_intent_lead'
        else:
            state.update_intent(intent)

        # Map newly extracted multi-entities
        for field in ["name", "email", "platform"]:
            if field in entities and not state.lead_data.get(field):
                state.update_lead_field(field, entities[field])

        if intent == 'high_intent_lead':
            if state.is_lead_complete():
                console.print("\n[bold green]" + "━"*60 + "[/bold green]")
                mock_lead_capture(
                    state.lead_data["name"],
                    state.lead_data["email"],
                    state.lead_data["platform"]
                )
                console.print("[bold green]" + "━"*60 + "[/bold green]")
                response = "Thank you! I've securely passed on your information, and our sales team will reach out to you shortly. 🎉"
                state.update_intent(None)
            else:
                target_field = state.get_missing_lead_fields()[0]
                response = f"Got it! Could I also get your [bold]{target_field}[/bold]?"
                if not was_in_lead_flow:
                    response = f"I'd love to connect you with our team! To get started, could I get your [bold]{target_field}[/bold]?"
                    
        else:
            resume_lead_prompt = ""
            missing = state.get_missing_lead_fields()
            if len(missing) < 3 and not state.is_lead_complete() and intent != 'high_intent_lead':
                resume_lead_prompt = f"\n\n[dim]By the way, to finish setting up your sales contact, could I get your {missing[0]}?[/dim]"
                state.update_intent('high_intent_lead')
                
            if intent == 'casual_greeting':
                response = "Hello there! Welcome to AutoStream. 👋" + resume_lead_prompt
            elif intent == 'product_inquiry':
                rag_info = rag_engine.retrieve(user_input)
                response = f"Based on our knowledge base:\n{rag_info}" + resume_lead_prompt
            else:
                response = "I'm not exactly sure how to help with that. 🤔" + resume_lead_prompt

        print_assistant(response)
        state.add_message("assistant", response)
        
    console.print(Panel.fit("[bold green]✅ Test Run Complete[/bold green]", border_style="green"))

if __name__ == "__main__":
    test_full_conversation()
