import json
from openai import AsyncOpenAI
from .db import supabase, get_user_profile

async def create_timeline(user_id: str, client: AsyncOpenAI):
    """
    Generates a wedding day timeline based on date and style.
    """
    # 1. Fetch User Context
    profile = get_user_profile(user_id)
    date = profile.get('wedding_date', 'TBD')
    style = profile.get('style', 'Traditional')
    venue = profile.get('venue', 'Unknown Venue')

    # 2. Prompt for Context-Aware Timeline
    # We explicitly ask for JSON to ensure we can parse it easily
    system_prompt = f"""
    You are an expert wedding coordinator. Create a detailed wedding timeline for a '{style}' wedding at '{venue}' on {date}.
    
    Rules:
    - If style is 'Formal', start later (e.g., 5:00 PM ceremony) and include a seated dinner.
    - If style is 'Casual' or 'Daytime', start earlier and be shorter.
    - Standard flow: Arrival -> Ceremony -> Cocktail Hour -> Reception -> Exit. (You can modify or add events based on the style)
    
    Output strictly as valid JSON with this structure:
    {{
        "timeline": [
            {{ "time": "15:00", "event": "Guest Arrival", "description": "Welcome drinks served" }},
            {{ "time": "15:30", "event": "Ceremony", "description": "Exchange of vows" }}
        ]
    }}
    """

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Generate my timeline."}
            ],
            response_format={"type": "json_object"},
            temperature=0.7
        )

        # 3. Parse and Save
        content = response.choices[0].message.content
        data = json.loads(content)
        events = data.get("timeline", [])

        if events:
            # Clear old timeline for this user (to avoid duplicates if regenerated)
            supabase.table("timelines").delete().eq("user_id", user_id).execute()

            # Insert new rows
            rows_to_insert = [
                {
                    "user_id": user_id,
                    "time_slot": event["time"],
                    "event_name": event["event"],
                    "description": event.get("description", "")
                }
                for event in events
            ]
            supabase.table("timelines").insert(rows_to_insert).execute()
            
        return events

    except Exception as e:
        print(f"Timeline Generation Error: {e}")
        return []

async def update_timeline_event(user_id: str, time_slot: str, new_event_name: str):
    """
    Helper function to update a specific time slot (Used by Chat Tools).
    """
    # This is a simplified update logic: it looks for a matching time and updates the event name
    supabase.table("timelines").update({"event_name": new_event_name})\
        .eq("user_id", user_id)\
        .eq("time_slot", time_slot)\
        .execute()
    return f"Updated {time_slot} to {new_event_name}"