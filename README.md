# AutoStream AI Agent

AutoStream is a lightweight, intent-driven conversational AI agent designed to answer product inquiries, manage state context, and seamlessly transition into high-intent lead collection flows.

## ✨ Terminal Interface Preview

![AutoStream Terminal Preview](./Termial_pic.jpg)

## 🚀 Setup & Running Locally

1. **Navigate to the root directory** (`servicehive`).
2. **Install dependencies**. Ensure you have Python 3.8+ installed, then run:
   ```bash
   pip install -r requirements.txt
   ```
3. **Set your API Key**. The agent uses the OpenAI SDK (`gpt-4o-mini`) for fast, dynamic intent classification.
   Make sure you have an `.env` file in the root directory structured like this:
   ```env
   OPENAI_API_KEY=sk-proj-...
   ```
4. **Run the Agent**:
   ```bash
   python main.py
   ```
   *Type your queries into the terminal to chat with the agent! Type "quit" or "exit" to stop.*

## 🧠 Architecture Overview

AutoStream is built around a lightweight, modular orchestration architecture natively constructed in Python. We explicitly elected a raw Python implementation over monolithic orchestration frameworks (like LangChain or LangGraph) to fiercely maximize speed, predictability, and developer flexibility while vastly reducing operational overhead and deployment complexity. 

At the core is an intelligent `IntentDetector` utilizing OpenAI's `gpt-4o-mini` for sub-second, highly confident structural classifications mapping to specific systemic intents. Depending on the intent, the logic is strictly routed. For `product_inquiry`, our custom built `RAGEngine` runs an isolated TF-IDF/Jaccard semantic similarity keyword search over the local knowledge base (`autostream_kb.json`) bypassing any heavy external vector DB dependencies entirely. 

State is safely and cohesively managed by a `ConversationState` Python Dataclass structure which handles context buffering and intent locking. It acts as an ephemeral memory store holding exactly the last 6 turns of conversations to avoid bloat. If our models evaluate a user as a `high_intent_lead`, the `ConversationState` locks into focus to dynamically extract and isolate specific entity data points (Name, Email, Platform). Crucially, the logic permits mid-flow topic swapping without wiping the active memory cache or requiring destructive restarts, executing a seamless UX while ultimately funneling successfully extracted leads to the `LeadCollector` module. 

## 📱 Deploying to WhatsApp via Webhooks

To integrate AutoStream into WhatsApp so your users can chat externally, you can use the Meta WhatsApp Business Cloud API.

1. **Host your Service**: Wrap the logic from `main.py` in a basic web server using a framework like **FastAPI** or **Flask**.
   
2. **Handle the Webhook Payload**: 
   Expose an endpoint (e.g., `POST /webhook`). When WhatsApp blindly forwards user texts to this endpoint, pass the `Text` string into the core logic hook we have established. Take the resulting dynamically generated `response`, and POST it back out through the WhatsApp Graph API to the user's phone.

3. **Persistent State Management**:
   Since WhatsApp is stateless, you will need to map `ConversationState` instances to distinct WhatsApp phone numbers. A simple global Dictionary/Map (`phone_number -> ConversationState_object`) allows you to run multiple independent user journeys concurrently on the same server. For production persistence, offload this dictionary to a Redis cache!

4. **Connect Meta API**: 
   Deploy your service publicly (using ngrok for local testing, or a cloud provider for production) and paste your HTTPS webhook URL into your registered WhatsApp Facebook Developer Portal to bridge the ecosystems.
