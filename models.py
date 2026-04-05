from sqlmodel import Field, Session, SQLModel, create_engine, select
from fastapi import Depends
from typing import Annotated
import datetime

class Expense(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    amount: float 
    category: str
    date: datetime.date 
    


