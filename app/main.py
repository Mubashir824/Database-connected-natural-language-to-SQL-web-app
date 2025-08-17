from fastapi import FastAPI, Response, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from uuid import uuid4
from model import write_query_and_execute  # Make sure 'model.py' is in the same directory
from model import data_base_connect 
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def homepage():
    with open("static/index.html", "r") as f:
        return f.read()
    

user_sessions = {}

class InputData(BaseModel):
    db_type: str
    db_path: str | None = None
    user: str | None = None
    password: str | None = None
    host: str | None = None
    port: int | None = None
    db_name: str | None = None

@app.post("/database_connect")
async def database_connect(data: InputData, response: Response):
    session_id = str(uuid4())
    db = data_base_connect(
        db_type=data.db_type,
        db_path=data.db_path,
        user=data.user,
        password=data.password,
        host=data.host,
        port=data.port,
        db_name=data.db_name
    )
    user_sessions[session_id] = db
    response.set_cookie(key="session_id", value=session_id, httponly=True)
    return {"message": f"Connected to {data.db_type} database successfully!"}

class UseModel(BaseModel):
    question: str

@app.post("/use_model")
async def use_model(data: UseModel, request: Request):
    session_id = request.cookies.get("session_id")
    if not session_id or session_id not in user_sessions:
        return {"error": "Invalid or expired session"}
    db = user_sessions[session_id]
    output = write_query_and_execute(data.question, db)
    return {"output": output}
