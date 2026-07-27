# main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy import Column, String, Integer, Enum
from database import Base, engine, get_db
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy.exc import IntegrityError
import hashlib
import jwt
from datetime import datetime, timedelta

# Initialize FastAPI application
app = FastAPI()

# Define security scheme
security = HTTPBearer()

# Define SQLAlchemy models
class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    assignee = Column(String)
    priority = Column(String)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    password = Column(String)

# Define Pydantic models
class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    email: str
    password: str

class TaskRequest(BaseModel):
    title: str
    assignee: str
    priority: str

# Create database tables
Base.metadata.create_all(engine)

# Root route
@app.get("/")
def root():
    return {"status": "running", "docs": "/docs"}

# Health route
@app.get("/health")
def health():
    return {"status": "healthy"}

# Authentication routes
@app.post("/api/v1/auth/register")
def register(request: RegisterRequest):
    db = next(get_db())
    user = User(email=request.email, password=hashlib.sha256(request.password.encode()).hexdigest())
    try:
        db.add(user)
        db.commit()
        return {"status": "registered"}
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Email already registered")

@app.post("/api/v1/auth/login")
def login(request: LoginRequest):
    db = next(get_db())
    user = db.query(User).filter(User.email == request.email).first()
    if not user or user.password != hashlib.sha256(request.password.encode()).hexdigest():
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = jwt.encode({"email": user.email, "exp": datetime.utcnow() + timedelta(minutes=30)}, "secret_key", algorithm="HS256")
    return {"token": token}

# Task routes
@app.get("/api/v1/tasks")
def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    return [{"id": task.id, "title": task.title, "assignee": task.assignee, "priority": task.priority} for task in tasks]

@app.post("/api/v1/tasks")
def create_task(request: TaskRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(token.credentials, "secret_key", algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    db = next(get_db())
    task = Task(title=request.title, assignee=request.assignee, priority=request.priority)
    db.add(task)
    db.commit()
    return {"id": task.id, "title": task.title, "assignee": task.assignee, "priority": task.priority}

@app.put("/api/v1/tasks/{task_id}")
def update_task(task_id: int, request: TaskRequest, token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(token.credentials, "secret_key", algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    db = next(get_db())
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.title = request.title
    task.assignee = request.assignee
    task.priority = request.priority
    db.commit()
    return {"id": task.id, "title": task.title, "assignee": task.assignee, "priority": task.priority}

@app.delete("/api/v1/tasks/{task_id}")
def delete_task(task_id: int, token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(token.credentials, "secret_key", algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    db = next(get_db())
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {"status": "deleted"}