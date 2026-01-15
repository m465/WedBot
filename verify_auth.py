import requests
import sys

BASE_URL = "http://127.0.0.1:8004"

def test_auth_flow():
    # 1. Signup/Login
    username = "testuser_auth"
    password = "securepassword123"
    
    print(f"Testing with user: {username}")
    
    # Try login first
    login_payload = {"username": username, "password": password}
    response = requests.post(f"{BASE_URL}/auth/login", json=login_payload)
    
    if response.status_code == 401:
        print("User not found, signing up...")
        signup_response = requests.post(f"{BASE_URL}/auth/signup", json=login_payload)
        if signup_response.status_code != 200:
            print(f"Signup failed: {signup_response.text}")
            return False
        # Login again
        response = requests.post(f"{BASE_URL}/auth/login", json=login_payload)
        
    if response.status_code != 200:
        print(f"Login failed: {response.text}")
        return False
        
    token_data = response.json()
    token = token_data["access_token"]
    print(f"Login successful. Token: {token[:10]}...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. Test Secured Endpoints
    print("\nTesting /generate-timeline...")
    # Note: No body needed as we removed UserOnlyRequest requirement or dependency on body
    timeline_response = requests.post(f"{BASE_URL}/generate-timeline", headers=headers, json={})
    
    if timeline_response.status_code == 200:
        print("Timeline request successful.")
    else:
        print(f"Timeline request failed: {timeline_response.status_code} - {timeline_response.text}")
        # It might fail due to LLM content generation issues, but auth should pass (not 401)
        if timeline_response.status_code == 401:
            return False

    print("\nTesting /generate-budget...")
    budget_response = requests.post(f"{BASE_URL}/generate-budget", headers=headers, json={})
    
    if budget_response.status_code == 200:
        print("Budget request successful (or at least authorized).")
        print(budget_response.json())
    else:
        print(f"Budget request failed: {budget_response.status_code} - {budget_response.text}")
        if budget_response.status_code == 401:
            return False
            
    return True

if __name__ == "__main__":
    try:
        if test_auth_flow():
            print("\nVerification Passed!")
            sys.exit(0)
        else:
            print("\nVerification Failed!")
            sys.exit(1)
    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)
