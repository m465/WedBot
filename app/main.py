from fastapi import FastAPI, HTTPException
from models.chat import ChatRequest, ChatResponse
from core.llm import generate_response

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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8004, reload=True)
