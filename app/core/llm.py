from openai import AsyncOpenAI
import os
from dotenv import load_dotenv
from .db import get_conversation_history, save_message

load_dotenv()
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# Derived from PDF: "Warm, direct, genuinely helpful, no fluff"
SYSTEM_PROMPT = """
You are WedBot, an AI-powered wedding planner for Wedlii. 
Your goal is to provide personalized, chat-based wedding planning assistance.
Your tone is warm, direct, genuinely helpful, and concise (no fluff).
Act like a knowledgeable friend who has planned lots of weddings.
"""

async def generate_response(user_input: str, user_id: str) -> str:
   # 1. Retrieve History (The "Memory")
    history = get_conversation_history(user_id)
    
    # 2. Construct Message List
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    # Add history
    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    
    # Add current user message
    messages.append({"role": "user", "content": user_input})

    # 3. Save User Message to DB
    save_message(user_id, "user", user_input)

    try:
        completion = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,
        )
        ai_reply = completion.choices[0].message.content
        
        # 4. Save Assistant Response to DB
        save_message(user_id, "assistant", ai_reply)
        
        return ai_reply
    except Exception as e:
        print(f"Error: {e}")
        return "I'm having trouble accessing my memory right now."