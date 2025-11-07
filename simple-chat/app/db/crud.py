from app.models.user import User
from app.models.message import Message
from app.models.room import Room
from app.db.base import get_session

def get_user_by_username(session, username: str):
    return session.query(User).filter(User.username == username).first()

def create_user(session, username, email, password_hash):
    user = User(username=username, email=email, password_hash=password_hash)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def save_message(session, room, from_user, text):
    msg = Message(room=room, from_user=from_user, text=text)
    session.add(msg)
    session.commit()
    session.refresh(msg)
    return msg

def get_room_messages(session, room):
    return session.query(Message).filter(Message.room == room).order_by(Message.timestamp).all()
