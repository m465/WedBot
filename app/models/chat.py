from pydantic import BaseModel

class ChatRequest(BaseModel):
    user_id: str
    message: str


class ChatResponse(BaseModel):
    response: str
    
# Used for /generate-timeline and /generate-checklist
class UserOnlyRequest(BaseModel):
    user_id: str