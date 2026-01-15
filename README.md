# 💍 WedBot - AI Wedding Planner

WedBot is an intelligent, AI-powered wedding planning companion designed to streamline the wedding planning process. It combines a conversational AI assistant with structured planning tools to help couples manage their budget, timeline, and tasks effectively.

## 🚀 Features

-   **💬 AI Chat Assistant**: Ask questions about vendors, etiquette, ideas, and more.
-   **📋 Smart Checklist**: Automatically generated to-do lists tailored to your wedding.
-   **📅 Day-of Timeline**: AI-optimized schedule for the big day.
-   **💰 Budget Calculator**: Estimate and track expenses with visual breakdowns.
-   **🏪 Vendor Discovery**: Find and shortlist vendors (simulated).
-   **📂 Exports**: Download your full plan as a PDF or export budgets and tasks to CSV.
-   **MySecure Authentication**: JWT-based login and signup system to protect your plans.

## 🛠️ Tech Stack

-   **Backend**: FastAPI, Python, OpenAI API
-   **Frontend**: Streamlit
-   **Database**: Supabase (PostgreSQL)
-   **Authentication**: OAuth2 with JWT (JSON Web Tokens)
-   **Visualization**: Plotly

## ⚙️ Installation & Setup

### Prerequisites
-   Python 3.8+
-   A Supabase account and project
-   An OpenAI API Key

### 1. Clone the Repository
```bash
git clone https://github.com/m465/WedBot.git
cd wedlii
```

### 2. Create a Virtual Environment
```bash
python -m venv wedbot_venv
# Windows
.\wedbot_venv\Scripts\Activate
# Mac/Linux
source wedbot_venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory with the following keys:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
OPENAI_API_KEY=your_openai_api_key
SECRET_KEY=your_random_secret_string
```

### 5. Running the Application

You need to run both the Backend and Frontend servers.

**Terminal 1: Backend (FastAPI)**
```bash
python -m app.main
# Server runs at http://127.0.0.1:8004
```

**Terminal 2: Frontend (Streamlit)**
```bash
streamlit run frontend/app.py
# App opens at http://localhost:8501
```

## 📖 Usage Guide

1.  **Sign Up**: Create an account on the welcome screen.
2.  **Login**: Access your dashboard.
3.  **Chat**: Use the "Chat Assistant" to ask questions like "Plan a rustic wedding budget for $20k".
4.  **Tools**: Navigate to "Smart Planner" to generate your Checklist, Timeline, and Budget.
5.  **Export**: Go to "Exports" to download your wedding plan PDF or data files.

## 🔒 Security

-   All endpoints are protected via JWT.
-   Passwords are hashed before storage.
-   Data export is secured and user-scoped.
