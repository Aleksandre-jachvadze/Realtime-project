from fastapi import FastAPI, WebSocket, HTTPException, status, Depends, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.ws.manager import ConnectionManager
from app.db.base import init_db, get_session
from app.db import crud
from app.core import security
from sqlalchemy.orm import Session

app = FastAPI()
manager = ConnectionManager()

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Init DB
init_db()

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/register")
async def register(username: str = Form(...), email: str = Form(...), password: str = Form(...), session: Session = Depends(get_session)):
    if crud.get_user_by_username(session, username):
        raise HTTPException(status_code=400, detail="Username taken")
    user = crud.create_user(session, username, email, security.hash_password(password))
    token = security.create_access_token({"sub": user.id})
    return {"access_token": token}

@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...), session: Session = Depends(get_session)):
    user = crud.get_user_by_username(session, username)
    if not user or not security.verify_password(password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = security.create_access_token({"sub": user.id})
    return {"access_token": token}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str):
    try:
        payload = security.verify_jwt_from_query(token)
        user_id = str(payload["sub"])
    except:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            action = data.get("action")
            if action == "join":
                await manager.join_room(user_id, data["room"])
            elif action == "leave":
                await manager.leave_room(user_id, data["room"])
            elif action == "message":
                # Save to DB
                session = next(get_session())
                crud.save_message(session, data["room"], user_id, data["text"])
                msg = {"from": user_id, "room": data["room"], "text": data["text"]}
                await manager.broadcast_room(data["room"], {"type": "message", "data": msg})
            elif action == "typing":
                await manager.broadcast_room(data["room"], {"type":"typing","user":user_id})
    except Exception:
        await manager.disconnect(user_id)
