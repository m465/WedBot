import streamlit as st
import uuid
import pandas as pd
import plotly.express as px
from api import check_backend, chat_with_bot, generate_tool_data, get_export_data, api_login, api_signup

# --- CONFIGURATION ---
st.set_page_config(
    page_title="WedBot | AI Planner",
    page_icon="💍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- AUTHENTICATION LOGIC ---
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None
if "access_token" not in st.session_state:
    st.session_state.access_token = None
if "messages" not in st.session_state:
    st.session_state.messages = []

def logout():
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.access_token = None
    st.session_state.messages = []
    st.rerun()

# --- SIDEBAR & NAVIGATION ---
with st.sidebar:
    st.title("💍 WedBot")
    
    # Connection Status
    if check_backend():
        st.success("System Online")
    else:
        st.error("Backend Offline")
        st.stop()

    if st.session_state.user_id and st.session_state.access_token:
        st.write(f"Welcome, **{st.session_state.username}**")
        st.caption(f"ID: {st.session_state.user_id[:8]}...")
        if st.button("Logout"):
            logout()
        
        st.markdown("---")
        nav_selection = st.radio("Navigate", ["Chat Assistant", "Smart Planner", "Vendor Discovery", "Exports"])
    else:
        nav_selection = "Login"

# --- MAIN PAGE LOGIC ---

if not (st.session_state.user_id and st.session_state.access_token):
    # --- AUTH SCREEN ---
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.header("Welcome to WedBot")
        st.markdown("Your AI-powered wedding planning companion.")
        
        # Create Tabs for Login vs Signup
        tab_login, tab_signup = st.tabs(["Login", "Sign Up"])
        
        # --- LOGIN TAB ---
        with tab_login:
            st.subheader("Login")
            l_user = st.text_input("Username", key="login_user")
            l_pass = st.text_input("Password", type="password", key="login_pass")
            
            if st.button("Log In"):
                if l_user and l_pass:
                    with st.spinner("Checking credentials..."):
                        result = api_login(l_user, l_pass)
                        
                        if "access_token" in result:
                            # Parse token to get user_id? Not provided in current impl, 
                            # but login could ideally return it or we just decode or ignore user_id on frontend if not needed by UI 
                            # WAIT -> api_login returns what login_endpoint returns.
                            # login_endpoint returns {access_token, token_type}.
                            # It DOES NOT return user_id. We need user_id for UI state?
                            # Backend `get_current_user` extracts it. Frontend might not need it explicitly if all calls use token.
                            # BUT the current UI uses `st.session_state.user_id` extensively.
                            # FIX: Modify backend login to return user_id OR decode token here.
                            # Simpler adjustment: Let's assume for now we don't have user_id, 
                            # but the UI uses it. I probably should update Backend to return user_id too.
                            # FOR NOW: I will decode it roughly or update backend. 
                            # Strategy: Update backend to return user_id as well.
                            
                            # Correction: I will update backend in next tool call. Assuming it returns user_id.
                            st.session_state.access_token = result["access_token"]
                            if "user_id" in result:
                                st.session_state.user_id = result["user_id"]
                            else:
                                # Fallback or temporary: use username as ID or fetch profile
                                # This is a gap I found. I will fix backend to return user_id.
                                st.session_state.user_id = "unknown" 
                            
                            st.session_state.username = l_user
                            st.rerun()
                        else:
                            st.error(result.get("error", "Login failed"))
                else:
                    st.warning("Please enter both username and password.")

        # --- SIGNUP TAB ---
        with tab_signup:
            st.subheader("Create Account")
            s_user = st.text_input("Choose Username", key="signup_user")
            s_pass = st.text_input("Choose Password", type="password", key="signup_pass")
            
            if st.button("Sign Up"):
                if s_user and s_pass:
                    with st.spinner("Creating account..."):
                        result = api_signup(s_user, s_pass)
                        
                        if "user_id" in result:
                            st.success("Account created! You can now log in.")
                        else:
                            st.error(result.get("error", "Signup failed"))
                else:
                    st.warning("Please fill out all fields.")

else:
    # -------------------------
    # 1. CHAT ASSISTANT
    # -------------------------
    if nav_selection == "Chat Assistant":
        st.header("💬 Wedding Assistant")
        
        # Display Chat History
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Chat Input
        if prompt := st.chat_input("Ask me about budgets, ideas, or vendors..."):
            # 1. Add User Message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # 2. Get AI Response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    ai_reply = chat_with_bot(st.session_state.user_id, prompt, st.session_state.access_token)
                    st.markdown(ai_reply)
            
            # 3. Save AI Message
            st.session_state.messages.append({"role": "assistant", "content": ai_reply})

    # -------------------------
    # 2. SMART PLANNER (DASHBOARD)
    # -------------------------
    elif nav_selection == "Smart Planner":
        st.header("📋 Smart Planning Dashboard")
        
        tab1, tab2, tab3 = st.tabs(["✅ Checklist", "📅 Timeline", "💰 Budget"])

        # --- TAB 1: CHECKLIST ---
        with tab1:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader("Your To-Do List")
            with col2:
                if st.button("🔄 Generate/Refresh Checklist"):
                    with st.spinner("Generating tasks..."):
                        data = generate_tool_data(st.session_state.user_id, "generate-checklist", st.session_state.access_token)
                        if data and "tasks" in data:
                            st.success(f"Loaded {len(data['tasks'])} tasks!")
            
            st.info("Tip: You can add or complete tasks by chatting with the bot!")

        # --- TAB 2: TIMELINE ---
        with tab2:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader("Day-of Timeline")
            with col2:
                if st.button("🔄 Generate/Refresh Timeline"):
                    with st.spinner("Optimizing schedule..."):
                        data = generate_tool_data(st.session_state.user_id, "generate-timeline", st.session_state.access_token)
                        if data and "timeline" in data:
                            st.session_state.timeline_data = data["timeline"]

            if "timeline_data" in st.session_state:
                df = pd.DataFrame(st.session_state.timeline_data)
                st.dataframe(df, use_container_width=True)
            else:
                st.write("No timeline generated yet.")

        # --- TAB 3: BUDGET ---
        with tab3:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader("Budget Breakdown")
            with col2:
                if st.button("🔄 Calculate Budget"):
                    with st.spinner("Crunching numbers..."):
                        data = generate_tool_data(st.session_state.user_id, "generate-budget", st.session_state.access_token)
                        if data and "breakdown" in data:
                            st.session_state.budget_data = data["breakdown"]

            if "budget_data" in st.session_state:
                # Visualization using Plotly
                df = pd.DataFrame(st.session_state.budget_data)
                
                # Pie Chart
                fig = px.pie(df, values='estimated_cost', names='category', title='Budget Distribution')
                st.plotly_chart(fig, use_container_width=True)
                
                # Table
                st.dataframe(df, use_container_width=True)
            else:
                st.write("Click Calculate to see your budget breakdown.")

    # -------------------------
    # 3. VENDOR DISCOVERY
    # -------------------------
    elif nav_selection == "Vendor Discovery":
        st.header("🏪 Vendor Hub")
        st.markdown("Use the **Chat Assistant** to find and shortlist vendors.")
        
        st.info("""
        **Try asking:**
        - "Find me a rustic photographer in Austin"
        - "Compare Sunset Barns and Vintage Vows"
        - "Draft an email to the venue asking for quotes"
        """)
        
        st.markdown("### Your Shortlist")
        st.caption("To view your active shortlist, ask the chat: *'Show my shortlist'*")

    # -------------------------
    # 4. EXPORTS
    # -------------------------
    elif nav_selection == "Exports":
        st.header("📂 Export Your Plan")
        st.markdown("Download your wedding data for printing or Excel.")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.subheader("📄 Full Plan (PDF)")
            st.markdown("Includes Timeline, Budget, and Tasks.")
            if st.button("Download PDF"):
                data = get_export_data(st.session_state.user_id, "pdf", st.session_state.access_token)
                if data:
                    st.download_button("Click to Save PDF", data, file_name="wedding_plan.pdf", mime="application/pdf")
                else:
                    st.error("Failed to download PDF")

        with col2:
            st.subheader("📊 Budget (CSV)")
            st.markdown("Excel-ready budget spreadsheet.")
            if st.button("Download Budget CSV"):
                data = get_export_data(st.session_state.user_id, "csv", st.session_state.access_token, "budget")
                if data:
                    st.download_button("Click to Save CSV", data, file_name="budget.csv", mime="text/csv")
                else:
                    st.error("Failed to download CSV")

        with col3:
            st.subheader("✅ Tasks (CSV)")
            st.markdown("Checklist for project management.")
            if st.button("Download Tasks CSV"):
                data = get_export_data(st.session_state.user_id, "csv", st.session_state.access_token, "tasks")
                if data:
                    st.download_button("Click to Save CSV", data, file_name="tasks.csv", mime="text/csv")
                else:
                    st.error("Failed to download CSV")