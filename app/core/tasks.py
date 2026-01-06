from .db import supabase

async def add_task(user_id: str, title: str):
    try:
        supabase.table("tasks").insert({
            "user_id": user_id, 
            "title": title,
            "status": "pending"
        }).execute()
        return f"✅ Added '{title}' to your to-do list."
    except Exception as e:
        return f"Error adding task: {str(e)}"

async def complete_task(user_id: str, task_keyword: str):
    response = supabase.table("tasks").select("*")\
        .eq("user_id", user_id)\
        .eq("status", "pending")\
        .ilike("title", f"%{task_keyword}%")\
        .execute()

    matches = response.data
    
    if not matches:
        return f"❌ I couldn't find a pending task matching '{task_keyword}'. Check your list?"

    # 2. Update the first match
    task_id = matches[0]['id']
    real_title = matches[0]['title']
    
    supabase.table("tasks").update({"status": "completed"})\
        .eq("id", task_id).execute()
        
    return f"🎉 Great job! marked '{real_title}' as complete."

def get_pending_tasks_summary(user_id: str):
    """
    Returns a string of pending tasks for the AI Context.
    """
    response = supabase.table("tasks").select("title")\
        .eq("user_id", user_id)\
        .eq("status", "pending")\
        .limit(20)\
        .execute()
    
    if not response.data:
        return "No pending tasks."
    
    return "\n".join([f"- {t['title']}" for t in response.data])