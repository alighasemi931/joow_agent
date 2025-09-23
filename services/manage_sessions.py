# services/manage_sessions.py
from models.model import Session, Message
from databases.database import SessionLocal
import streamlit as st
from langchain.schema import HumanMessage, AIMessage    

def get_or_create_session(mode: str):
    """
    Returns the session ID if it exists in st.session_state.
    Otherwise, creates a new session in the database and stores its ID in st.session_state.
    """
    db = SessionLocal()
    try:
        # Check if a session is already running for this mode
        session_key = f"{mode}_session_id"
        if session_key in st.session_state:
            session_id = st.session_state[session_key]
            # Ensure the session exists in the database
            session = db.query(Session).filter(Session.id == session_id).first()
            if session:
                return session_id

        # If no session exists, create a new one
        new_session = Session(mode=mode)
        db.add(new_session)
        db.commit()
        db.refresh(new_session)
        
        st.session_state[session_key] = new_session.id
        return new_session.id
    finally:
        db.close()

def load_messages(session_id: int):
    """Loads message history from the database for a specific session."""
    db = SessionLocal()
    try:
        messages = db.query(Message).filter(Message.session_id == session_id).order_by(Message.timestamp.asc()).all()
        # Convert to LangChain format
        history = []
        for msg in messages:
            if msg.role == 'human':
                history.append(HumanMessage(content=msg.content))
            elif msg.role == 'ai':
                history.append(AIMessage(content=msg.content))
        return history
    finally:
        db.close()

def save_message(session_id: int, role: str, content: str):
    """Saves a new message to the database."""
    db = SessionLocal()
    try:
        new_message = Message(session_id=session_id, role=role, content=content)
        db.add(new_message)
        db.commit()
    finally:
        db.close()
