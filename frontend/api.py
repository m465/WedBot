import requests
import pandas as pd
import streamlit as st

BASE_URL = "http://localhost:8004"

def check_backend():
    """Checks if the backend is online."""
    try:
        requests.get(f"{BASE_URL}/")
        return True
    except requests.exceptions.ConnectionError:
        return False


def chat_with_bot(user_id: str, message: str, token: str):
    """Sends message to Chat API."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(f"{BASE_URL}/chat", headers=headers, json={"user_id": user_id, "message": message})
        response.raise_for_status()
        return response.json()["response"]
    except Exception as e:
        st.error(f"Chat Error: {e}")
        return "I'm having trouble connecting to my brain right now."

def generate_tool_data(user_id: str, endpoint: str, token: str):
    """Generic handler for Checklist, Timeline, and Budget generation."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(f"{BASE_URL}/{endpoint}", headers=headers, json={"user_id": user_id})
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Generation Error ({endpoint}): {e}")
        return None

def get_export_data(user_id: str, format_type: str, token: str, report_type: str = None):
    """Fetches key export data as bytes."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        params = {"user_id": user_id, "format": format_type}
        if report_type:
            params["report_type"] = report_type
            
        response = requests.get(f"{BASE_URL}/export", headers=headers, params=params)
        
        if response.status_code == 200:
            return response.content
        else:
            return None
    except Exception:
        return None

def api_signup(username, password):
    try:
        response = requests.post(f"{BASE_URL}/auth/signup", json={"username": username, "password": password})
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": response.json().get("detail", "Signup failed")}
    except Exception as e:
        return {"error": str(e)}

def api_login(username, password):
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json={"username": username, "password": password})
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": response.json().get("detail", "Login failed")}
    except Exception as e:
        return {"error": str(e)}
