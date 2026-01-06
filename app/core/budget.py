import json
from openai import AsyncOpenAI
from .db import supabase, get_user_profile

async def generate_budget_breakdown(user_id: str, client: AsyncOpenAI):
    """
    Allocates total budget across categories based on wedding details.
    """
    # 1. Fetch User Context
    profile = get_user_profile(user_id)
    total_budget = profile.get('budget', 0)
    guest_count = profile.get('guest_count', 0)
    style = profile.get('style', 'Traditional')
    venue = profile.get('venue', 'Unknown')

    if not total_budget or total_budget == 0:
        return {"error": "Total budget is not set. Please tell me your budget first."}

    tasks_res = supabase.table("tasks").select("title").eq("user_id", user_id).execute()
    
    # Extract titles (e.g., ["Book Venue", "Find Photographer"])
    task_list = [t['title'] for t in tasks_res.data] if tasks_res.data else []

    if not task_list:
        return {
            "error": "No checklist found. I need to know your tasks to create a budget. Please generate your checklist first."
        }

    # 2. Prompt for Financial AI
    system_prompt = f"""
    You are an expert wedding financial planner.
    The user has a total budget of ${total_budget} for a wedding with {guest_count} guests.
    Style: {style}. Venue: {venue}.

    USER'S TASK LIST:
    {", ".join(task_list)}
    
    INSTRUCTIONS:
    1. Identify budget categories from the task list above.
    2. Allocate funds based on standard wedding percentages (e.g. Venue ~40%, Catering ~30%).
    3. **CRITICAL MATH CHECK:** The sum of all category amounts MUST equal EXACTLY {total_budget}. Not a dollar more, not a dollar less.
    4. If your calculation is off, adjust the 'Miscellaneous' or 'Decor' category to make the total match exactly {total_budget}.
    
    Example:
    If Budget is 1000 and you have [Venue: 600, Food: 500], the sum is 1100. THIS IS WRONG.
    Correct it to: [Venue: 500, Food: 500] (Sum: 1000).

    Output strictly as valid JSON:
    For Example:
    {{
        "breakdown": [
            {{ "category": "Venue", "amount": 5000 }},
            {{ "category": "Catering", "amount": 4000 }}
        ]
    }}
    """
    
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Create my budget breakdown."}
            ],
            response_format={"type": "json_object"},
            temperature=0.2 # Keep it low for math accuracy
        )

        # 3. Parse and Save
        content = response.choices[0].message.content
        data = json.loads(content)
        items = data.get("breakdown", [])

        if items:

            current_sum = sum(item["amount"] for item in items)
            
            if current_sum != total_budget and current_sum > 0:
                print(f"AI Math Mismatch: Sum is {current_sum}, Expected {total_budget}. Normalizing...")
                factor = total_budget / current_sum
                
                # Scale every item so the sum equals total_budget perfectly
                for item in items:
                    item["amount"] = round(item["amount"] * factor, 2)
            # Clear old budget data for this user
            supabase.table("budget_categories").delete().eq("user_id", user_id).execute()

            # Insert new rows
            rows_to_insert = [
                {
                    "user_id": user_id,
                    "category": item["category"],
                    "estimated_cost": item["amount"]
                }
                for item in items
            ]
            supabase.table("budget_categories").insert(rows_to_insert).execute()
            
        return items

    except Exception as e:
        print(f"Budget Generation Error: {e}")
        return []

async def update_category_amount(user_id: str, category: str, amount: float):
    """
    Updates a specific category's budget via Chat.
    """
    # Check if category exists
    response = supabase.table("budget_categories").select("*").eq("user_id", user_id).ilike("category", category).execute()
    
    if response.data:
        # Update existing
        supabase.table("budget_categories").update({"estimated_cost": amount})\
            .eq("id", response.data[0]['id']).execute()
        return f"Updated {category} budget to ${amount}"
    else:
        # Create new if not exists
        supabase.table("budget_categories").insert({
            "user_id": user_id, 
            "category": category, 
            "estimated_cost": amount
        }).execute()
        return f"Added new category {category} with budget ${amount}"