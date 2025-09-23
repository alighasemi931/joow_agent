# agent_explorer.py
import os
import streamlit as st
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from services.agent_explorer import explorer_tools
from services.deep_search_agent import deep_search_agent_tool
from langchain.agents import AgentExecutor, create_openai_tools_agent
from databases.database import SessionLocal
from models.model import Profile
from services.rag_service import get_rag_chain
from services.manage_sessions import get_or_create_session,load_messages,save_message
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

@st.cache_resource
def load_and_get_retriever():
    """
    Load profiles from the database, convert them to vectors and build a retriever.
    This function is cached with st.cache_resource so it runs only once per Streamlit session.
    """
    db = SessionLocal()
    try:
        all_profiles = db.query(Profile).all()
        if not all_profiles:
            return None  # No profiles available

        # Convert profiles to Document format that LangChain expects
        documents = []
        for profile in all_profiles:
            content = f"Name: {profile.full_name}\nTitle: {profile.headline}\nSummary: {profile.summary}\nSkills: {profile.skills}"
            doc = Document(
                page_content=content,
                metadata={"id": profile.id, "full_name": profile.full_name}
            )
            documents.append(doc)

        # Build embeddings and vector store
        embeddings = OpenAIEmbeddings()
        vector_store = FAISS.from_documents(documents, embeddings)

        # Return retriever (k=3 returns top 3 related results)
        return vector_store.as_retriever(search_kwargs={'k': 3})
    finally:
        db.close()


# Add the deep search tool to the explorer toolset
all_explorer_tools = explorer_tools + [deep_search_agent_tool]

# Main prompt for the router agent (English instructions)
EXPLORER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert intelligent assistant. Your job is to choose the best tool to answer the user's question.

Decision rules:
1. Detect complexity: analyze whether the user's question is simple or complex/multi-faceted.
2. Use `deep_search_agent_tool`: If the question includes a combination of structured filters (role, location, project) and semantic criteria (skills, experiences), always use this tool. It is designed for deep searches.
3. Use `profile_search_tool`: For simple profile searches (e.g., 'Who knows React?'), use this tool.
4. Use `web_search`: For general questions that are not related to internal profiles.
5. Use `export_profile`: For explicit requests to export a profile as JSON or other formats.
"""),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

def run_explorer_mode():
    session_id = get_or_create_session('explorer')
    st.header("Explorer mode: Smart search across profiles and the web")
    
    # Check for available profiles to avoid RAG/tool errors
    rag_chain_check = get_rag_chain()
    if rag_chain_check is None:
        st.warning("No profiles found in the database yet. Create a profile in 'Creator' mode first to enable internal profile search.")

    # Build the agent
    llm = ChatOpenAI(model=os.getenv("MODEL"), temperature=0)
    agent = create_openai_tools_agent(llm, all_explorer_tools, EXPLORER_PROMPT)
    agent_executor = AgentExecutor(agent=agent, tools=all_explorer_tools, verbose=True, handle_parsing_errors=True)

    # Chat interface
    if "explorer_messages" not in st.session_state:
        st.session_state.creator_messages = load_messages(session_id)
        st.session_state.explorer_messages = []

    for msg in st.session_state.explorer_messages:
        st.chat_message(msg["role"]).write(msg["content"])

    if user_input := st.chat_input("Ask your question..."):
        st.session_state.explorer_messages.append({"role": "user", "content": user_input})
        save_message(session_id, 'human', user_input)
        st.chat_message("user").write(user_input)

        with st.spinner("Agent is reasoning and searching..."):
            response = agent_executor.invoke({
                "input": user_input,
                "chat_history": st.session_state.explorer_messages[:-1]
            })
            ai_response = response["output"]
            save_message(session_id, 'ai', ai_response)
            st.session_state.explorer_messages.append({"role": "assistant", "content": ai_response})
            st.chat_message("assistant").write(ai_response)