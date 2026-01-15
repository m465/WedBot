from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

class AuthRequest(BaseModel):
    username: str
    password: str    

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: str

class UserOnlyRequest(BaseModel):
    user_id: str