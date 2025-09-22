import streamlit as st
import os
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from databases.database import SessionLocal  
from models.model import Profile            

@st.cache_resource
def get_rag_chain():
    """
    Load profiles from the database, build a retrieval-augmented generation (RAG) chain,
    and return it. Cached with st.cache_resource so it runs only once per Streamlit session.
    """
    db = SessionLocal()
    try:
        all_profiles = db.query(Profile).all()
        if not all_profiles:
            return None  # return None if there are no profiles

        # Convert profiles to Document format
        documents = [
            Document(
                page_content=(
                    f"Name: {p.full_name}\n"
                    f"Title: {p.headline}\n"
                    f"Summary: {p.summary}\n"
                    f"Skills: {p.skills}"
                ),
                metadata={"id": p.id, "full_name": p.full_name}
            )
            for p in all_profiles
        ]
        
        embeddings = OpenAIEmbeddings()
        vector_store = FAISS.from_documents(documents, embeddings)
        retriever = vector_store.as_retriever()

        # Prompt for the RAG chain. Instruct the model to answer using the provided context.
        # Responses should be accurate and presented in Persian.
        rag_prompt = ChatPromptTemplate.from_template(
            """Based on the context below, answer the user's question. Responses must be accurate and in Persian.
Context: {context}
Question: {input}
Answer:"""
        )
        
        llm = ChatOpenAI(model=os.getenv("MODEL", "gpt-4o-mini"), temperature=0)
        document_chain = create_stuff_documents_chain(llm, rag_prompt)
        
        # Build and return the full retrieval chain
        return create_retrieval_chain(retriever, document_chain)
    finally:
        db.close()