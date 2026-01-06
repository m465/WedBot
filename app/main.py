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
import io

app = FastAPI(title="WedBot API", version="0.1.0")

@app.get("/")
async def health_check():
    return {"status": "WedBot is active"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Milestone 1, Task 1: 
    Process user inputs and generate contextually relevant responses.
    """
    if not request.message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    bot_reply = await generate_response(request.message, request.user_id)
    
    return ChatResponse(response=bot_reply)


@app.post("/generate-checklist")
async def create_checklist_endpoint(
    request: UserOnlyRequest, 
    client: AsyncOpenAI = Depends(get_openai_client)
):
    
    if not request.user_id:
        raise HTTPException(status_code=400, detail="User ID is required")

    tasks = await generate_checklist(request.user_id, client)
    
    if not tasks:
        return {"message": "Failed to generate tasks or tasks already exist."}
        
    return {"message": "Checklist created successfully", "count": len(tasks), "tasks": tasks}

@app.post("/generate-timeline")
async def generate_timeline_endpoint(
    request: UserOnlyRequest,
    client: AsyncOpenAI = Depends(get_openai_client)
):
    if not request.user_id:
        raise HTTPException(status_code=400, detail="User ID is required")
        
    events = await create_timeline(request.user_id, client)
    
    if not events:
        return {"message": "Could not generate timeline."}
        
    return {"message": "Timeline generated", "timeline": events}

@app.post("/generate-budget")
async def generate_budget_endpoint(
    request: UserOnlyRequest,
    client: AsyncOpenAI = Depends(get_openai_client)
):
    result = await generate_budget_breakdown(request.user_id, client)
    
    if isinstance(result, dict) and "error" in result:
        return result # Return the error message if budget is missing
        
    return {"message": "Budget breakdown created", "breakdown": result}

@app.get("/export")
async def export_data_endpoint(user_id: str, format: str = "pdf", report_type: Optional[str] = None):
    """
    Milestone 2 Task 5: Export Data
    
    - report_type: 'budget', 'tasks', 'timeline' (ignored if format=pdf, which exports all)
    - format: 'pdf' or 'csv'
    - user_id: query parameter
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
    uvicorn.run("main:app", host="127.0.0.1", port=8004, reload=True)
