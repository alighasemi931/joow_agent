from typing import List, TypedDict
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI

from services.agent_explorer import structured_sql_search, semantic_search_on_subset

class DeepSearchState(TypedDict):
    original_query: str
    sql_search_results: List[str]
    semantic_search_results: str
    final_answer: str

def run_structured_search(state: DeepSearchState):
    """Node 1: Run structured SQL-style filtering based on the original query."""
    print("--- running structured search node ---")
    query = state["original_query"]
    # In a real system you would parse the user's natural language query into structured
    # filter arguments using an LLM or a parser. Here we use a simple heuristic example.
    role = "senior" if "senior" in query.lower() or "ارشد" in query else None

    candidates = structured_sql_search.invoke({"role": role})
    return {"sql_search_results": candidates}

def run_semantic_search(state: DeepSearchState):
    """Node 2: Run a semantic search limited to the candidate subset returned above."""
    print("--- running semantic search node ---")
    query = state["original_query"]
    candidates = state.get("sql_search_results", [])

    if not candidates:
        return {"semantic_search_results": "No candidates found during the initial filtering step."}

    results = semantic_search_on_subset.invoke({"query": query, "candidate_names": candidates})
    return {"semantic_search_results": results}

def generate_final_response(state: DeepSearchState):
    """Node 3: Generate the final answer using an LLM, combining structured and semantic results."""
    print("--- generating final response ---")
    llm = ChatOpenAI(model="gpt-4o", temperature=0.3)

    prompt = f"""Based on the information below, produce a complete and concise answer to the user's original question.

User's original query: {state['original_query']}

Initial filter results (candidates): {state['sql_search_results']}
Semantic search results (candidate profile details):
{state['semantic_search_results']}

Final answer (please provide the answer in Persian):
"""
    response = llm.invoke(prompt)
    return {"final_answer": response.content}

def get_deep_search_graph():
    """Construct and compile the deep-search workflow graph."""
    workflow = StateGraph(DeepSearchState)

    workflow.add_node("structured_searcher", run_structured_search)
    workflow.add_node("semantic_searcher", run_semantic_search)
    workflow.add_node("final_generator", generate_final_response)

    workflow.set_entry_point("structured_searcher")
    workflow.add_edge("structured_searcher", "semantic_searcher")
    workflow.add_edge("semantic_searcher", "final_generator")
    workflow.add_edge("final_generator", END)

    return workflow.compile()