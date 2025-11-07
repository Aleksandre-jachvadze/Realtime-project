from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    room: str
    from_user: str
    text: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
