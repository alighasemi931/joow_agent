#  services/deep_search_agent.py
from langchain_core.tools import tool
from agents.deep_search_agent import get_deep_search_graph

@tool
def deep_search_agent_tool(query: str) -> str:
    """
    Tool for complex, multi-faceted queries that require filtering by multiple criteria
    (e.g., role, skill, project, and location).

    Example: "Find a senior Python engineer who has worked with AWS and was not on project Phoenix."
    Do NOT use this tool for simple queries.
    """
    graph = get_deep_search_graph()
    inputs = {"original_query": query}
    final_state = graph.invoke(inputs)
    return final_state.get("final_answer", "Deep search returned no results.")

