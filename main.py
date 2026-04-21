import sys
import os
import time
from rich.console import Console
from rich.panel import Panel
from dotenv import load_dotenv

load_dotenv()

from agent.intent_detector import IntentDetector
from agent.rag_engine import RAGEngine
from agent.state_manager import ConversationState
from agent.lead_capture import mock_lead_capture

console = Console()

def print_assistant(message: str):
    """Prints a beautified assistant message using rich."""
    # Replace markdown bolding to rich's syntax
    message = message.replace("**", "")
    console.print(f"\n[bold magenta]🤖 AutoStream Assistant:[/bold magenta] [white]{message}[/white]")

def main():
    console.print(Panel.fit("[bold cyan]🚀 Booting up AutoStream AI Agent...[/bold cyan]", border_style="cyan"))
    
    rag_engine = RAGEngine()
    state = ConversationState()
    
    if not os.environ.get("OPENAI_API_KEY"):
         console.print("[bold yellow]⚠️ Warning: OPENAI_API_KEY environment variable is not set.[/bold yellow]")
         console.print("[dim]The agent will default to using 'product_inquiry' as fallback intent.[/dim]\n")
         
    intent_detector = IntentDetector()
    
    time.sleep(0.5)
    print_assistant("Hello! 👋 I'm the AutoStream AI Assistant. How can I help you today?\n[dim](Type 'quit' or 'exit' to end the conversation)[/dim]")
    
    while True:
        try:
            # Emulate realistic chat prompt natively in terminal
            user_input = console.input("\n[bold green]👤 You:[/bold green] ").strip()
        except (KeyboardInterrupt, EOFError):
            print_assistant("Goodbye! Have a fantastic day! ✨")
            break
            
        if not user_input:
            continue
            
        if user_input.lower() in ['quit', 'exit']:
            print_assistant("Goodbye! Have a fantastic day! ✨")
            break
            
        state.add_message("user", user_input)
        
        # 1) Detect Intent, Confidence, and Multi-Entities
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

        # 2) Immediately capture any extracted entities regardless of intent
        # This fixes the issue of the user providing multiple fields at the exact same time
        for field in ["name", "email", "platform"]:
            if field in entities and not state.lead_data.get(field):
                state.update_lead_field(field, entities[field])

        # 3) Process Responses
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
                    
            print_assistant(response)
            state.add_message("assistant", response)
            continue
            
        # Handle general intents
        resume_lead_prompt = ""
        missing = state.get_missing_lead_fields()
        
        if len(missing) < 3 and not state.is_lead_complete() and intent != 'high_intent_lead':
            resume_lead_prompt = f"\n\n[dim]By the way, to finish setting up your sales contact, could I get your {missing[0]}?[/dim]"
            state.update_intent('high_intent_lead') 
            
        if intent == 'casual_greeting':
            response = "Hello there! Welcome to AutoStream. Feel free to ask about our pricing, product offerings, or if you'd like to get set up with our sales team! ✨" + resume_lead_prompt
            
        elif intent == 'product_inquiry':
            rag_info = rag_engine.retrieve(user_input)
            response = f"Based on our knowledge base:\n{rag_info}"
            if not resume_lead_prompt:
                response += "\n\nCan I clarify anything else for you?"
            else:
                response += resume_lead_prompt
                
        else:
            response = "I'm not exactly sure how to help with that. Could you rephrase your question? 🤔" + resume_lead_prompt

        print_assistant(response)
        state.add_message("assistant", response)

if __name__ == "__main__":
    main()
