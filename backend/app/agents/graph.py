import logging
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes.query_analyzer import analyze_query
from app.agents.nodes.query_planner import plan_query
from app.agents.nodes.source_router import route_sources
from app.agents.nodes.retrieval import retrieve
from app.agents.nodes.evidence_aggregator import aggregate_evidence
from app.agents.nodes.verifier import verify
from app.agents.nodes.answer_generator import generate_answer
from app.agents.nodes.hybrid_retrieval import hybrid_retrieve
from app.agents.nodes.memory_retriever import retrieve_memory
from app.agents.nodes.verification import verify_sources
from app.llm.base import LLMProviderError
from app.llm.providers import LLMProviderManager

logger = logging.getLogger(__name__)

class ChatGraph:
    def __init__(self, manager, registry=None, checkpointer=None):
        self.manager, self.registry = manager, registry
        graph = StateGraph(AgentState)
        graph.add_node("query_analyzer", analyze_query)
        graph.add_node("memory_retrieval", self.memory_retrieval)
        graph.add_node("query_planner", plan_query)
        graph.add_node("source_router", route_sources)
        graph.add_node("retrieval", self.retrieval)
        graph.add_node("evidence_aggregator", aggregate_evidence)
        graph.add_node("verifier", verify_sources)
        graph.add_node("answer_generator", self.answer)
        graph.set_entry_point("query_analyzer")
        graph.add_edge("query_analyzer", "memory_retrieval")
        graph.add_edge("memory_retrieval", "query_planner")
        graph.add_edge("query_planner", "source_router")
        graph.add_conditional_edges("source_router", lambda s: "answer_generator" if s.get("query_intent") == "conversational" else "retrieval")
        graph.add_edge("retrieval", "evidence_aggregator")
        graph.add_edge("evidence_aggregator", "verifier")
        graph.add_edge("verifier", "answer_generator")
        graph.add_edge("answer_generator", END)
        self.graph = graph.compile(checkpointer=checkpointer)

    async def retrieval(self, state):
        return await hybrid_retrieve(state, self.registry, getattr(self, "indexed_retriever", None))

    async def memory_retrieval(self, state):
        return retrieve_memory(state, getattr(self, "memory_service", None))

    async def answer(self, state):
        if state.get("query_intent") == "conversational":
            provider_name, provider = self.manager.select(state.get("active_provider"))
            prompt = ("Relevant memory:\n" + "\n".join(state.get("memory_context", [])) + "\n\n" if state.get("memory_context") else "") + state["user_query"]
            try: text = await provider.ainvoke(state["message_history"] + [HumanMessage(prompt)], state.get("model"))
            except LLMProviderError:
                fallback = self.manager.fallback(provider_name)
                if not fallback: raise
                provider_name, provider = fallback; text = await provider.ainvoke(state["message_history"] + [HumanMessage(prompt)], state.get("model"))
            return {"generated_answer": text, "active_provider": provider_name, "progress": [{"stage": "answer", "message": "Answered conversationally without external retrieval"}]}
        return await generate_answer(state, self.manager)

    async def invoke(self, history: list[dict], text: str, provider: str | None, model: str | None, conversation_id: str | None = None, indexed_retriever=None, memory_service=None, user_id: str = "anonymous") -> dict:
        self.indexed_retriever = indexed_retriever
        self.memory_service = memory_service
        messages = [SystemMessage("You are an enterprise project intelligence assistant.")]
        messages.extend(HumanMessage(x["content"]) if x["role"] == "user" else AIMessage(x["content"]) for x in history)
        config = {"configurable": {"thread_id": conversation_id or "new-conversation"}}
        result = await self.graph.ainvoke({"conversation_id": conversation_id, "user_id": user_id, "user_query": text, "message_history": messages, "active_provider": provider, "model": model, "iteration": 0, "max_iterations": 2, "retrieved_evidence": [], "retrieval_errors": [], "memory_context": [], "progress": []}, config=config if getattr(self.graph, "checkpointer", None) else None)
        return {"response": result.get("generated_answer", ""), "provider": result.get("active_provider"), "error": "; ".join(result.get("retrieval_errors", [])) or None, "progress": result.get("progress", []), "citations": result.get("citation_metadata", []), "intent": result.get("query_intent"), "retrieval_mode": result.get("retrieval_mode", "live"), "evidence": result.get("retrieved_evidence", [])}

