from typing import TypedDict
from langgraph.graph import StateGraph, END

from app.retriever import retrieve_docs
from app.llm import generate_answer
from app.prompt import FALLBACK_RESPONSE


class State(TypedDict):
    """State schema for RAG pipeline."""
    query: str
    context: str
    answer: str
    sources: list


def retrieve(state: State) -> dict:
    """
    Retrieve relevant BNS sections from vector store.

    Returns top 3 most relevant sections.
    """
    docs = retrieve_docs(state["query"], top_k=3)

    # Extract text and metadata from documents
    context_parts = []
    sources = []

    for doc in docs:
        context_parts.append(doc.page_content)
        sources.append({
            "section": doc.metadata.get("section", "Unknown"),
            "chapter": doc.metadata.get("chapter", ""),
            "score": doc.metadata.get("score", 0)
        })

    context = "\n\n".join(context_parts) if context_parts else ""

    return {
        "context": context,
        "sources": sources
    }


def validate_context(state: State) -> dict:
    """
    Validate if retrieved context is sufficient.

    If context is empty or insufficient, return fallback response.
    """
    if not state["context"] or len(state["context"].strip()) < 10:
        return {
            "answer": FALLBACK_RESPONSE,
            "sources": []
        }

    # Context is valid, continue to generation
    return {}


def generate_answer_node(state: State) -> dict:
    """
    Generate answer using LLM based on retrieved context.

    Uses strict prompting to prevent hallucinations.
    """
    answer = generate_answer(state["query"], state["context"])
    return {"answer": answer}


def build_rag_graph() -> StateGraph:
    """
    Build the LangGraph state machine for RAG pipeline.

    Flow: retrieve → validate_context → generate_answer
    """
    builder = StateGraph(State)

    # Add nodes
    builder.add_node("retrieve", retrieve)
    builder.add_node("validate_context", validate_context)
    builder.add_node("generate_answer", generate_answer_node)

    # Set entry point
    builder.set_entry_point("retrieve")

    # Define edges
    builder.add_edge("retrieve", "validate_context")

    # Conditional edge: if validation failed (has answer), end; else generate
    builder.add_conditional_edges(
        "validate_context",
        lambda s: END if s.get("answer") else "generate_answer"
    )

    builder.add_edge("generate_answer", END)

    return builder.compile()


# Compiled graph singleton
_rag_graph = None

def get_rag_graph():
    """Get or create the compiled RAG graph."""
    global _rag_graph
    if _rag_graph is None:
        _rag_graph = build_rag_graph()
    return _rag_graph


def run_rag(query: str) -> dict:
    """
    Execute the RAG pipeline for a given query.

    Args:
        query: User's legal question

    Returns:
        Dict with 'answer' and 'sources' keys
    """
    graph = get_rag_graph()
    result = graph.invoke({"query": query, "context": "", "answer": "", "sources": []})

    return {
        "answer": result.get("answer", FALLBACK_RESPONSE),
        "sources": result.get("sources", [])
    }
