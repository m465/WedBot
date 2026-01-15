from fastapi import FastAPI, HTTPException, Depends 
from .models.chat import ChatRequest, ChatResponse, UserOnlyRequest
from .core.llm import generate_response
from .core.deps import get_openai_client
from .core.planning import generate_checklist
from openai import AsyncOpenAI
from .core.timeline import create_timeline
from .core.budget import generate_budget_breakdown  
from fastapi.responses import StreamingResponse
from .core.export import generate_csv, generate_pdf
from typing import Optional
from app.models.chat import ChatRequest, ChatResponse, UserOnlyRequest, AuthRequest, Token # <--- Update imports
from app.core.db import create_user_account, verify_user_login # <--- Import new DB functions
from app.core.security import create_access_token, get_current_user
from datetime import timedelta
from fastapi.middleware.cors import CORSMiddleware
from openai import AsyncOpenAI
import io

app = FastAPI(title="WedBot API", version="0.1.0")

# CORS (Keep existing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def health_check():
    return {"status": "WedBot is active"}

@app.post("/auth/signup")
async def signup_endpoint(creds: AuthRequest):
    result = create_user_account(creds.username, creds.password)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.post("/auth/login", response_model=Token)
async def login_endpoint(creds: AuthRequest):
    user = verify_user_login(creds.username, creds.password)
    if "error" in user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    # 2. Create JWT Token
    access_token_expires = timedelta(minutes=300)
    access_token = create_access_token(
        data={"sub": user["user_id"]}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer", "user_id": user["user_id"]}
    

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, user_id: str = Depends(get_current_user)):
    if not request.message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    bot_reply = await generate_response(request.message, user_id)
    
    return ChatResponse(response=bot_reply)


@app.post("/generate-checklist")
async def create_checklist_endpoint(
    user_id: str = Depends(get_current_user),
    client: AsyncOpenAI = Depends(get_openai_client)
):
    
    if not user_id:
        raise HTTPException(status_code=400, detail="User ID is required")

    tasks = await generate_checklist(user_id, client)
    
    if not tasks:
        return {"message": "Failed to generate tasks or tasks already exist."}
        
    return {"message": "Checklist created successfully", "count": len(tasks), "tasks": tasks}

@app.post("/generate-timeline")
async def generate_timeline_endpoint(
    user_id: str = Depends(get_current_user),
    client: AsyncOpenAI = Depends(get_openai_client)
):
    # if not request.user_id:
    #     raise HTTPException(status_code=400, detail="User ID is required")
        
    events = await create_timeline(user_id, client)
    
    if not events:
        return {"message": "Could not generate timeline."}
        
    return {"message": "Timeline generated", "timeline": events}

@app.post("/generate-budget")
async def generate_budget_endpoint(
    user_id: str = Depends(get_current_user),
    client: AsyncOpenAI = Depends(get_openai_client)
):
    result = await generate_budget_breakdown(user_id, client)
    
    if isinstance(result, dict) and "error" in result:
        return result # Return the error message if budget is missing
        
    return {"message": "Budget breakdown created", "breakdown": result}

@app.get("/export")
async def export_data_endpoint(
    format: str = "pdf", 
    report_type: Optional[str] = None,
    user_id: str = Depends(get_current_user) # Secured now!
):
    """
    Milestone 2 Task 5: Export Data
    
    - report_type: 'budget', 'tasks', 'timeline' (ignored if format=pdf, which exports all)
    - format: 'pdf' or 'csv'
    - user_id: Extracted from Token
    """
    
    if format == "csv":
        if not report_type:
            raise HTTPException(status_code=400, detail="For CSV export, you must provide a 'report_type' (budget, tasks, or timeline).")
        # Generate CSV
        csv_content = generate_csv(user_id, report_type)
        if not csv_content:
            raise HTTPException(status_code=404, detail="No data found for this report type")
            
        # Return as file download
        return StreamingResponse(
            io.StringIO(csv_content),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={report_type}.csv"}
        )
    
    elif format == "pdf":
        # Generate PDF (Full Plan)
        pdf_buffer = generate_pdf(user_id)
        
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=wedding_plan.pdf"}
        )
    
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use 'pdf' or 'csv'.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8004, reload=True)
