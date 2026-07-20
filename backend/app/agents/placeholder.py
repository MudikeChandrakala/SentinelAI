"""
Placeholder for the LangGraph multi-agent pipeline.

Planned topology (NOT implemented yet):
    Sensor Agent -> Vision Agent -> Operations Agent -> Risk Analysis Agent
        -> conditional Emergency Agent
        -> on-demand Copilot Agent

This file intentionally contains no LangGraph graph construction, no Gemini
calls, and no risk-scoring logic. It exists only to reserve the module path
so routers/services can import from `app.agents` once the graph is built.
"""
