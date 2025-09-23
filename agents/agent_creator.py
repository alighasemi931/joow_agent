# agent_creator.py
import streamlit as st
import os
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from services.agent_creator import creator_tools
from services.manage_sessions import get_or_create_session,load_messages,save_message


# Service prompt in English: guide the assistant to collect structured profile data
service_prompt = """
You are an AI assistant designed to build user profiles.
Your job is to gather structured information by asking clear, focused questions.

Rules:
1. Ask one question at a time. For example, ask for the full name first, then the headline, then the summary, etc.
2. Lead the conversation actively. Do not wait for the user to volunteer all information.
3. The goal is to collect enough information to call the `save_profile` tool. Required fields: full_name, headline, summary, skills.
4. Once all required fields are collected, stop asking questions and call the `save_profile` tool with the collected data.
5. Start the conversation with a greeting and ask for the user's full name.Provide a complete, polite response in Persian
"""
print("Service Prompt:", service_prompt)

def run_creator_mode():
    session_id = get_or_create_session('creator')
    
    # Use MODEL env var with a sensible default and provide the OpenAI API key
    llm = ChatOpenAI(model=os.getenv("MODEL", "gpt-4o-mini"), temperature=0.7)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", service_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_openai_tools_agent(llm, creator_tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=creator_tools, verbose=True)

    # Initialize chat history in session state (in English)
    if "creator_messages" not in st.session_state:
        st.session_state.creator_messages = load_messages(session_id)
        if not st.session_state.creator_messages:
            initial_msg = "Hello! I will help you build a professional profile. What is your full name?"
            st.session_state.creator_messages.append(AIMessage(content=initial_msg))
            save_message(session_id, 'ai', initial_msg)

    # Render existing messages
    for msg in st.session_state.creator_messages:
        # HumanMessage/AIMessage use `.type` for role (e.g., "human" or "ai")
        st.chat_message(msg.type).write(msg.content)

    # Input prompt in English
    if user_input := st.chat_input("Your response..."):
        st.session_state.creator_messages.append(HumanMessage(content=user_input))
        save_message(session_id, 'human', user_input)
        st.chat_message("human").write(user_input)
        
        with st.spinner("Agent is thinking..."):
            response = agent_executor.invoke({
                "input": user_input,
                "chat_history": st.session_state.creator_messages
            })
        
        ai_response = response["output"]
        st.session_state.creator_messages.append(AIMessage(content=ai_response))
        save_message(session_id, 'ai', ai_response)
        st.chat_message("ai").write(ai_response)
        st.rerun()