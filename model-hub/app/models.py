# app/models.py
from pydantic import BaseModel, Field
from typing import List, Optional


class Message(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[Message]
    stream: bool = False
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


class ErrorResponse(BaseModel):
    message: str
    code: str
    type: str = "api_error"
    status_code: int = 400
    param: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "error": {
                "message": self.message,
                "type": self.type,
                "code": self.code,
                "param": self.param,
            }
        }

    @property
    def error(self) -> dict:
        return {
            "message": self.message,
            "type": self.type,
            "code": self.code,
            "param": self.param,
        }
