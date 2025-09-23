# agent_explorer.py
import os
import streamlit as st
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from services.agent_explorer import explorer_tools
from langchain.agents import AgentExecutor, create_openai_tools_agent
from databases.database import SessionLocal
from models.model import Profile
from services.rag_service import get_rag_chain
from services.manage_sessions import get_or_create_session,load_messages,save_message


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


EXPLORER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an intelligent assistant operating in Explorer mode. Use available tools to answer the user's question.

Decision rules:
1.  Detect intent: Decide whether the user's question concerns internal profiles/people/skills or general/public information that requires web search.
2.  Use `profile_search_tool` for questions like "Who has skill X?" or "Summarize person Y's profile".
3.  Use `web_search` for general topics, news, or public knowledge (e.g., "What is Python?" or "What's the latest React version?").
4.  Use `export_profile` when the user explicitly requests exporting a profile (JSON or other formats).
5.  Final answer: Provide a complete, polite response in Persian. If web_search was used, cite sources in the response if available."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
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
    agent = create_openai_tools_agent(llm, explorer_tools, EXPLORER_PROMPT)
    agent_executor = AgentExecutor(agent=agent, tools=explorer_tools, verbose=True)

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
            response = agent_executor.invoke({"input": user_input})
            ai_response = response["output"]
            save_message(session_id, 'ai', ai_response)
            st.session_state.explorer_messages.append({"role": "assistant", "content": ai_response})
            st.chat_message("assistant").write(ai_response)