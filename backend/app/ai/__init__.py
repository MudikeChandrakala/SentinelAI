"""
SentinelAI multi-agent intelligence layer.

Sprint 3A scope: a rule-based, sequential LangGraph pipeline
(SensorAgent -> OperationsAgent -> RiskAgent -> EmergencyAgent) that reads
current plant state and produces a risk assessment with recommended
actions. No LLM/Gemini calls, chat endpoint, or frontend wiring — those
are Sprint 3B.

See `app.ai.graph` for the compiled graph and DB-loading entrypoint, and
`app.ai.state` for the shared typed state passed between nodes.
"""
