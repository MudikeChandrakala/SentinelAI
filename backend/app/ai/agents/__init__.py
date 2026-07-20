"""
Individual LangGraph node functions for the SentinelGraph pipeline.

Each module exposes a single `run_<name>_agent(state) -> dict` function
matching LangGraph's node signature: read whatever the previous stages put
into `SentinelState`, do pure rule-based analysis (no I/O, no LLM calls),
and return the partial state update for its own key.
"""
