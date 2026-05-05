"""Phase 2: autonomous content engine.

The assignment calls for LangGraph. This module keeps the node structure explicit and provides a
lightweight local orchestration path so the project remains runnable even when LangGraph is not
installed.
"""

from __future__ import annotations

import json
from typing import Dict, List, TypedDict

try:  # pragma: no cover - optional dependency.
    from langchain_core.tools import tool  # type: ignore
except ImportError:  # pragma: no cover - local fallback.

    def tool(func):
        return func


try:  # pragma: no cover - optional dependency.
    from langgraph.graph import END, StateGraph  # type: ignore
except ImportError:  # pragma: no cover - local fallback.
    END = "__end__"
    StateGraph = None


class ContentState(TypedDict, total=False):
    bot_id: str
    persona: str
    topic: str
    search_query: str
    search_results: List[str]
    post_content: str


@tool
def mock_searxng_search(query: str) -> str:
    """Return deterministic, hardcoded headlines for the requested topic."""

    lowered = query.lower()
    if "crypto" in lowered or "bitcoin" in lowered:
        return "Bitcoin hits new all-time high amid regulatory ETF approvals; traders debate leverage risk."
    if "ai" in lowered or "openai" in lowered or "model" in lowered:
        return "OpenAI releases a new model while regulators question safety, labor impact, and market concentration."
    if "finance" in lowered or "rates" in lowered or "markets" in lowered:
        return "Markets price in higher-for-longer rates as trading desks rotate into defensive assets."
    if "privacy" in lowered or "social" in lowered or "surveillance" in lowered:
        return "Privacy advocates warn about new social media tracking features and growing surveillance concerns."
    if "electric" in lowered or "ev" in lowered or "climate" in lowered:
        return "EV adoption rises while analysts debate battery durability, charging infrastructure, and subsidies."
    return "General technology headlines discuss regulation, product launches, and shifting consumer sentiment."


def _choose_topic(persona: str) -> str:
    lowered = persona.lower()
    if any(keyword in lowered for keyword in ("crypto", "ai", "technology", "elon", "space")):
        return "ai and crypto"
    if any(keyword in lowered for keyword in ("markets", "interest rates", "roi", "trading")):
        return "markets and interest rates"
    if any(keyword in lowered for keyword in ("privacy", "nature", "capitalism", "monopolies")):
        return "privacy and tech monopolies"
    return "technology trends"


def decide_search_node(state: ContentState) -> ContentState:
    """Node 1: decide what the bot wants to research."""

    topic = _choose_topic(state["persona"])
    return {"topic": topic, "search_query": topic}


def web_search_node(state: ContentState) -> ContentState:
    """Node 2: execute the mock search tool."""

    result = mock_searxng_search(state["search_query"])
    return {"search_results": [result]}


def _draft_post(persona: str, topic: str, context: str) -> str:
    if "optimistic" in persona.lower() or "tech maximalist" in persona.lower():
        tone = "Bold take: innovation keeps winning."
    elif "critical" in persona.lower() or "doomer" in persona.lower():
        tone = "Here is the warning sign everyone is missing."
    elif "finance" in persona.lower() or "roi" in persona.lower():
        tone = "Translation: the market is moving, and money is on the table."
    else:
        tone = "Current take:"

    post = (
        f"{tone} {topic} is the story today. {context} "
        "The signal is obvious, and the noise is what people confuse for analysis."
    )
    return post[:280]


def draft_post_node(state: ContentState) -> ContentState:
    """Node 3: produce the final post content as a strict JSON-ready payload."""

    persona = state["persona"]
    topic = state["topic"]
    context = state["search_results"][0]
    return {"post_content": _draft_post(persona, topic, context)}


def _build_graph():
    if StateGraph is None:
        return None

    graph = StateGraph(ContentState)
    graph.add_node("decide_search", decide_search_node)
    graph.add_node("web_search", web_search_node)
    graph.add_node("draft_post", draft_post_node)
    graph.set_entry_point("decide_search")
    graph.add_edge("decide_search", "web_search")
    graph.add_edge("web_search", "draft_post")
    graph.add_edge("draft_post", END)
    return graph.compile()


GRAPH = _build_graph()


def run_content_graph(bot_id: str, persona: str) -> Dict[str, str]:
    """Run the Phase 2 graph and return the strict JSON object required by the assignment."""

    initial_state: ContentState = {"bot_id": bot_id, "persona": persona}
    if GRAPH is not None:
        result = GRAPH.invoke(initial_state)
    else:
        state = decide_search_node(initial_state)
        state.update(initial_state)
        state.update(web_search_node(state))
        state.update(draft_post_node(state))
        result = state

    payload = {
        "bot_id": bot_id,
        "topic": result["topic"],
        "post_content": result["post_content"],
    }
    return payload


def generate_bot_post(bot_id: str, persona: str) -> str:
    """Return the phase 2 payload encoded as strict JSON."""

    return json.dumps(run_content_graph(bot_id, persona), ensure_ascii=True)
