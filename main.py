# main.py
import streamlit as st
from dotenv import load_dotenv
import os

# Load environment variables (API key) from .env
load_dotenv()

st.set_page_config(layout="wide")

# Check for API key
if not os.getenv("OPENAI_API_KEY"):
    st.error("OpenAI API key not found. Please add it to your .env file.")
else:
    from databases.database import init_db
    from agents.agent_creator import run_creator_mode
    from agents.agent_explorer import run_explorer_mode
    # A function to initialize the database that runs only once
    @st.cache_resource
    def initialize_database():
        init_db()
        return True

    # Create database file and tables
    if initialize_database():
        # This message is shown only once on the first run
        st.sidebar.success("Database initialized successfully.")

    st.title("Chat-Agent Profile Builder")

    mode = st.sidebar.radio(
        "Select mode:",
        ('Creator', 'Explorer')
    )

    if mode == 'Creator':
        st.header("Creator mode: Let's build your profile!")
        run_creator_mode()
    else:
        # Clear creator chat history when switching modes
        if "creator_messages" in st.session_state:
            del st.session_state.creator_messages
        run_explorer_mode()