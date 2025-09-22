# AI-Powered Knowledge Profile Agent

This project is a prototype of a chat-agent designed to interactively build and explore structured knowledge profiles. It was developed as part of a technical assessment for a Senior AI Engineer / Expert Agent Developer role.

The agent operates in two distinct modes:
-   **Creator Mode**: The agent proactively interviews a user to collect structured information and build a knowledge profile.
-   **Explorer Mode**: The agent allows users to query the collection of profiles using natural language, leveraging both internal knowledge and external web search capabilities.

## ✨ Core Features

-   **Dual-Mode Interface**: Clear separation between `Creator` and `Explorer` modes via a simple UI.
-   **Agentic Data Collection**: In Creator Mode, the agent uses LangChain's `create_openai_tools_agent` to drive conversations and save structured data using a `save_profile` tool.
-   **Advanced RAG Querying**: Explorer Mode uses a Retrieval-Augmented Generation (RAG) pipeline to answer questions based on the profiles stored in the database.
-   **Router Agent Architecture**: The Explorer agent acts as a router, intelligently deciding whether to query the internal profile database (`profile_search_tool`) or the public internet (`web_search_tool`).
-   **Web Search Integration**: Integrated with Tavily AI for real-time web search to answer general knowledge questions, with sources cited in the responses.
-   **Structured Data Export**: The agent can export a user's profile to a clean JSON format using the `export_profile` tool.
-   **Persistent Memory**: Profiles are stored in a relational SQLite database, and their embeddings are indexed in a FAISS vector store for efficient semantic search.

## 🏗️ Architectural Design

The application follows a modular, service-oriented architecture. The primary components are:

-   **UI (Streamlit)**: Provides the web interface for user interaction.
-   **Agent Runtime (LangChain)**: Manages the core agentic loop, tool execution, and state.
-   **Agents**:
    -   `Creator Agent`: A tool-based agent for structured data gathering.
    -   `Explorer Agent`: A router agent that delegates tasks to the appropriate tool.
-   **Tools**: Reusable functions the agents can call:
    -   `profile_search_tool`: Queries the internal RAG pipeline.
    -   `web_search_tool`: Fetches information from the internet via Tavily.
    -   `export_profile`: Dumps a user profile to JSON.
-   **Data Layer**:
    -   `SQLite`: Stores structured profile data (name, headline, skills, etc.).
    -   `FAISS`: A local vector store for semantic search on profile embeddings.