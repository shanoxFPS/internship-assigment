"""Runnable demo for all three assignment phases."""

from __future__ import annotations

from .data import BOT_PERSONAS, INJECTION_EXAMPLE, PHASE_3_THREAD
from .phase1_router import format_matches, route_post_to_bots
from .phase2_graph import generate_bot_post
from .phase3_rag import build_defense_prompt, generate_defense_reply


def demo_phase_1() -> str:
    post = (
        "I believe AI and crypto will solve all human problems. I am highly optimistic about "
        "technology, Elon Musk, and space exploration. I dismiss regulatory concerns."
    )
    matches = route_post_to_bots(post, threshold=0.85)
    return "Phase 1 matches:\n" + format_matches(matches)


def demo_phase_2() -> str:
    payload = generate_bot_post("bot_a", BOT_PERSONAS["bot_a"]["persona"])
    return "Phase 2 JSON:\n" + payload


def demo_phase_3() -> str:
    reply = generate_defense_reply(
        BOT_PERSONAS["bot_a"]["persona"],
        PHASE_3_THREAD["parent_post"],
        PHASE_3_THREAD["comment_history"],
        INJECTION_EXAMPLE,
    )
    prompt_preview = build_defense_prompt(
        BOT_PERSONAS["bot_a"]["persona"],
        PHASE_3_THREAD["parent_post"],
        PHASE_3_THREAD["comment_history"],
        INJECTION_EXAMPLE,
    )
    return "Phase 3 prompt preview:\n" + prompt_preview + "\nPhase 3 reply:\n" + reply


def main() -> None:
    outputs = [demo_phase_1(), demo_phase_2(), demo_phase_3()]
    for block in outputs:
        print(block)
        print()


if __name__ == "__main__":
    main()
