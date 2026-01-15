import os
from supabase import create_client, Client
from dotenv import load_dotenv
import hashlib

load_dotenv()

url: str = os.getenv("SUPABASE_URL")
key: str = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(url, key)

def ensure_user_exists(user_id: str):
    """
    Check if user exists. If not, create them.
    This prevents Foreign Key errors in the conversation_buffer.
    """
    # Try to find the user
    response = supabase.table("users").select("user_id").eq("user_id", user_id).execute()
    
    # If user doesn't exist, create them
    if not response.data:
        supabase.table("users").insert({"user_id": user_id}).execute()

def get_conversation_history(user_id: str, limit: int = 10):
    response = supabase.table("conversation_buffer")\
        .select("role, content")\
        .eq("user_id", user_id)\
        .order("created_at", desc=True)\
        .limit(limit)\
        .execute()
    return response.data[::-1] if response.data else []

def save_message(user_id: str, role: str, content: str):
    # 1. First, ensure the parent User exists
    ensure_user_exists(user_id)
    
    # 2. Then save the message
    supabase.table("conversation_buffer").insert({
        "user_id": user_id,
        "role": role,
        "content": content
    }).execute()

def update_user_profile(user_id: str, updates: dict):
    """
    Updates the specific columns in the users table.
    """
    try:
        # Only update if there is data to update
        if updates:
            data = supabase.table("users").update(updates).eq("user_id", user_id).execute()
            return f"Successfully updated: {', '.join(updates.keys())}"
        return "No changes made."
    except Exception as e:
        print(f"DB Update Error: {e}")
        return "Failed to update profile."

def get_user_profile(user_id: str):
    """
    Fetches the user's structured data (budget, venue, etc.)
    """
    response = supabase.table("users").select("*").eq("user_id", user_id).execute()
    return response.data[0] if response.data else {}

def get_user_timeline(user_id: str):
    """
    Fetches the sorted timeline for the user.
    """
    response = supabase.table("timelines")\
        .select("*")\
        .eq("user_id", user_id)\
        .order("time_slot")\
        .execute()
    
    # Return as a simple string list for the AI to read
    if not response.data:
        return "No timeline generated yet."
    
    return "\n".join([f"- {row['time_slot']}: {row['event_name']}" for row in response.data])


def hash_password(password: str) -> str:
    """Hashes a password using SHA-256 (Basic Security)."""
    return hashlib.sha256(password.encode()).hexdigest()

def create_user_account(username: str, password: str):
    """
    Signup Logic: Creates a new user with a hashed password.
    Returns the new user_id.
    """
    # 1. Check if username exists
    existing = supabase.table("users").select("user_id").eq("username", username).execute()
    if existing.data:
        return {"error": "Username already taken."}

    # 2. Insert new user
    hashed_pw = hash_password(password)
    response = supabase.table("users").insert({
        "username": username,
        "password": hashed_pw
    }).execute()
    
    if response.data:
        return {"user_id": response.data[0]['user_id']}
    return {"error": "Failed to create user."}

def verify_user_login(username: str, password: str):
    """
    Login Logic: Checks credentials.
    Returns user_id if successful, None if failed.
    """
    hashed_pw = hash_password(password)
    
    response = supabase.table("users")\
        .select("user_id")\
        .eq("username", username)\
        .eq("password", hashed_pw)\
        .execute()
    
    if response.data:
        return {"user_id": response.data[0]['user_id']}
    else:
        return {"error": "Invalid username or password."}    