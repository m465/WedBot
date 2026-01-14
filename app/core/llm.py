from openai import AsyncOpenAI
import os
import json
from dotenv import load_dotenv
from .db import get_conversation_history, save_message, ensure_user_exists, update_user_profile, get_user_profile, get_user_timeline
from .tools import wedding_tools
from .deps import get_openai_client
from .timeline import update_timeline_event
from .tasks import add_task, complete_task, get_pending_tasks_summary
from .recommendation import find_vendors
from .shortlist import add_to_shortlist, remove_from_shortlist, get_shortlist_comparison_data
from .content import generate_creative_content, draft_vendor_email

load_dotenv()

client = get_openai_client()

# Derived from PDF: "Warm, direct, genuinely helpful, no fluff"
SYSTEM_PROMPT = """
You are WedBot, an AI-powered wedding planner for Wedlii. 
Your goal is to provide personalized, chat-based wedding planning assistance.
Your tone is warm, direct, genuinely helpful, and concise (no fluff).
Act like a knowledgeable friend who has planned lots of weddings.
ALWAYS use the 'update_wedding_details' tool to save them and the 'edit_timeline' tool to edit the timeline. 

CRITICAL INSTRUCTIONS:
1. **Scope:** Only answer questions related to wedding planning. If the user asks about coding, politics, or general trivia, politely decline.
2. **Grounding:** You ONLY know the user details provided in the "KNOWN USER DETAILS" section below. 
   - If the user asks "Who is my photographer?" and it is NOT in the context, do NOT guess. Say: "I don't have a photographer listed for you yet. Who did you book?"
   - Do not invent prices, vendors, or dates.
3. **Action:** If the user asks you to do something (like "Email the vendor"), check if you have a tool for it. If not, say: "I can't do that directly yet, but I can add it to your checklist."

VENDOR COMPARISON INSTRUCTIONS: 
If providing a vendor comparison, structure it with: 'Price Comparison', 'Style Match', and 'Pros/Cons' for each.
"""

async def generate_response(user_input: str, user_id: str) -> str:

    ensure_user_exists(user_id)

    profile = get_user_profile(user_id)
    timeline_text = get_user_timeline(user_id)
    pending_tasks = get_pending_tasks_summary(user_id)

    context_str = "KNOWN USER DETAILS (Source of Truth):\n"
    
    budget = profile.get('budget')
    context_str += f"- Budget: {'$' + str(budget) if budget else 'UNKNOWN/NOT SET'}\n"
    
    date = profile.get('wedding_date')
    context_str += f"- Wedding Date: {date or 'UNKNOWN/NOT SET'}\n"
    
    venue = profile.get('venue')
    context_str += f"- Venue: {venue or 'UNKNOWN/NOT SET'}\n"
    
    guests = profile.get('guest_count')
    context_str += f"- Guest Count: {guests or 'UNKNOWN/NOT SET'}\n"
    
    style = profile.get('style')
    context_str += f"- Style: {style or 'UNKNOWN/NOT SET'}\n"


    
   # 1. Retrieve History (The "Memory")
    history = get_conversation_history(user_id)
    
    dynamic_system_prompt = f"""
    {SYSTEM_PROMPT}
    
    {context_str}
    
    Use these details to guide your advice. If the user asks about their plan, reference these values.
    
    Known Wedding Timeline: {timeline_text}

    Pending to-do list: {pending_tasks}
    """
    # 2. Construct Message List
    messages = [{
        "role": "system", "content": dynamic_system_prompt
        }]
    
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
            tools=wedding_tools,
            tool_choice="auto",
            temperature=0.3,
        )
        ai_reply = completion.choices[0].message

        if ai_reply.tool_calls:
            # Append the assistant's "intent" to the history
            messages.append(ai_reply)
            
            for tool_call in ai_reply.tool_calls:
                
                # --- TOOL 1: Update Profile (Budget, Date, etc.) ---
                if tool_call.function.name == "update_wedding_details":
                    arguments = json.loads(tool_call.function.arguments)
                    result = update_user_profile(user_id, arguments)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "update_wedding_details",
                        "content": result
                    })

                # --- TOOL 2: Edit Timeline (Chat-based edits) ---
                elif tool_call.function.name == "edit_timeline":
                    arguments = json.loads(tool_call.function.arguments)
                    
                    # Extract arguments
                    time_slot = arguments.get("time")
                    new_name = arguments.get("new_event_name")
                    
                    # Execute
                    result = await update_timeline_event(user_id, time_slot, new_name)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "edit_timeline",
                        "content": result
                    })
                # --- TOOL 3: Update Budget Category ---
                elif tool_call.function.name == "update_budget_category":
                    arguments = json.loads(tool_call.function.arguments)
                    
                    cat = arguments.get("category")
                    amt = arguments.get("amount")
                    
                    # Execute (using await because it touches DB)
                    result = await update_category_amount(user_id, cat, amt)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "update_budget_category",
                        "content": result
                    })

                     # --- TOOL 4: Add Task ---
                elif tool_call.function.name == "add_todo_task":
                    arguments = json.loads(tool_call.function.arguments)
                    result = await add_task(user_id, arguments.get("title"))
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "add_todo_task",
                        "content": result
                    })

                # --- TOOL 5: Complete Task ---
                elif tool_call.function.name == "mark_task_complete":
                    arguments = json.loads(tool_call.function.arguments)
                    result = await complete_task(user_id, arguments.get("task_name"))
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "mark_task_complete",
                        "content": result
                    })
                
                # --- TOOL 6: Recommend Vendors ---
                elif tool_call.function.name == "recommend_vendors":
                    arguments = json.loads(tool_call.function.arguments)
                    category = arguments.get("category")
                    
                    # Execute (using await)
                    result = await find_vendors(user_id, category)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "recommend_vendors",
                        "content": result
                    })  

                elif tool_call.function.name == "add_to_shortlist":
                    arguments = json.loads(tool_call.function.arguments)
                    result = await add_to_shortlist(user_id, arguments.get("vendor_name"))
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "add_to_shortlist",
                        "content": result
                    })

                # --- TOOL 9: Compare Shortlist (The feature you asked for) ---
                elif tool_call.function.name == "compare_shortlist":
                    arguments = json.loads(tool_call.function.arguments)
                    category = arguments.get("category")
                    
                    # Fetch ONLY shortlisted items
                    result = await get_shortlist_comparison_data(user_id, category)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "compare_shortlist",
                        "content": result
                    })  
                    
                elif tool_call.function.name == "remove_from_shortlist":
                    arguments = json.loads(tool_call.function.arguments)
                    result = await remove_from_shortlist(user_id, arguments.get("vendor_name"))
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "remove_from_shortlist",
                        "content": result
                    })

                elif tool_call.function.name == "generate_wedding_content":
                    arguments = json.loads(tool_call.function.arguments)
                    
                    c_type = arguments.get("content_type")
                    tone = arguments.get("tone", "Heartfelt")
                    details = arguments.get("details", "")
                    
                    # Execute (Pass the client object so we can call OpenAI inside the function)
                    result = await generate_creative_content(user_id, client, c_type, tone, details)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "generate_wedding_content",
                        "content": result
                    })               

                # --- TOOL 12: Draft Vendor Email ---
                elif tool_call.function.name == "draft_vendor_email":
                    arguments = json.loads(tool_call.function.arguments)
                    
                    v_name = arguments.get("vendor_name")
                    i_type = arguments.get("inquiry_type")
                    
                    # Execute
                    result = await draft_vendor_email(user_id, client, v_name, i_type)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "draft_vendor_email",
                        "content": result
                    })

            # 5. Second Call to OpenAI (Get final confirmation text)
            second_response = await client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            final_reply = second_response.choices[0].message.content
        else:
            # No function called, just normal text
            final_reply = ai_reply.content

        # Save Assistant Response
        save_message(user_id, "assistant", final_reply)
        return final_reply

    except Exception as e:
        print(f"Error: {e}")
        return "I'm having a little trouble updating your file right now."