import json
from openai import AsyncOpenAI
from .db import supabase, get_user_profile

async def generate_checklist(user_id: str, client: AsyncOpenAI):
    """
    Generates a wedding checklist based on user profile and saves to DB.
    """
    # 1. Get Context
    profile = get_user_profile(user_id)
    style = profile.get('style', 'Traditional')
    wedding_date = profile.get('wedding_date', 'Unknown Date')
    venue = profile.get('venue', 'Unknown Venue')

    # 2. Prompt Engineering for JSON Output
    system_prompt = f"""
    You are an expert wedding planner. 
    Create a checklist of 10 essential tasks for a wedding with the following details:
    - Style: {style}
    - Venue: {venue}
    - Date: {wedding_date}
    
    Return the response ONLY as a JSON object with a key 'tasks', which is a list of strings.
    Example: {{ "tasks": ["Book photographer", "Send invites"] }}
    """

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Generate my checklist."}
            ],
            response_format={"type": "json_object"}, # Force JSON
            temperature=0.7
        )

        # 3. Parse JSON
        content = response.choices[0].message.content
        data = json.loads(content)
        task_titles = data.get("tasks", [])

        # 4. Save to Database (Bulk Insert)
        if task_titles:
            tasks_to_insert = [
                {"user_id": user_id, "title": title, "is_ai_generated": True}
                for title in task_titles
            ]
            supabase.table("tasks").insert(tasks_to_insert).execute()
            
        return task_titles

    except Exception as e:
        print(f"Checklist Generation Error: {e}")
        return []