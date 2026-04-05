from fastapi import FastAPI,Depends,HTTPException, Query
from pydantic import BaseModel
from contextlib import asynccontextmanager
from models import Expense
from typing import Annotated
from sqlmodel import Session, func,select,create_engine,SQLModel
from datetime import datetime

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create and connect to db on startup
    create_db_and_tables()
    yield

SessionDep = Annotated[Session, Depends(get_session)]
app = FastAPI(lifespan=lifespan)

'''
API endpoint to create an expense.
'''
@app.post('/expenses/')
def add_expense(expense:Expense,session: SessionDep) -> Expense:
    date_list = [int(i) for i in expense.date.split("-") ]
    expense.date = datetime(*date_list)
    session.add(expense)
    session.commit()
    session.refresh(expense)
    return expense

'''
Implement an API endpoint to retrieve a list of all expenses
'''
@app.get('/expenses/')
def get_expense(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
    ):
    expenses = session.exec(select(Expense).offset(offset).limit(limit)).all()
    return expenses

'''
API endpoint to retrieve expenses for a specific month.
'''
@app.get('/expenses/month/{year}/{month}/')
def get_monthly_expense(year,month,session: SessionDep):
    expenses = session.exec(select(Expense).where(Expense.date.year == year, Expense.date.month == month)).all()
    return expenses

'''
API endpoint to retrieve total expenses, total salary, 
and remaining amount.
'''
@app.get('/totals/')
def get_expense(
    session: SessionDep,
):
    total_expenses = session.exec(select(func.sum(Expense.amount))).scalar()
    total_salary = 5000
    remaining_amount = total_salary - total_expenses
    return {
        "total_expenses": total_expenses,
        "total_salary": total_salary,
        "remaining_amount": remaining_amount
    }



