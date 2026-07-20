# 🛡️ SentinelAI – AI-Powered Industrial Safety Intelligence Platform

> **ET AI Hackathon 2026 Prototype**

SentinelAI is an AI-powered industrial safety monitoring platform that combines real-time sensor simulation, intelligent risk assessment, and a multi-agent AI workflow to help identify hazardous situations before they escalate into serious incidents.

The system continuously monitors industrial plant conditions, generates alerts and incidents, calculates overall plant risk, recommends emergency actions, and allows operators to interact with the system using natural language through an AI-powered Copilot.

---

# 🚀 Features

- 📊 Real-time industrial safety dashboard
- 🌡️ Live sensor monitoring (Temperature, Gas, Smoke, Pressure)
- ⚠️ Automatic alert generation
- 🚨 Incident management
- 🗺️ Interactive plant risk heatmap
- 🤖 AI-powered Copilot
- 🧠 Multi-Agent AI pipeline using LangGraph
- 📡 Real-time updates using WebSockets
- 💾 SQLite database for persistent storage
- ⚡ FastAPI backend
- ⚛️ React frontend

---

# 🏗️ System Architecture

```
                    User

                      │

                      ▼

         React + Vite Frontend Dashboard

                      │

           REST APIs + WebSockets

                      │

                      ▼

               FastAPI Backend

                      │

           Industrial Simulation Engine

                      │

                      ▼

                SQLite Database

                      │

              LangGraph Workflow

                      │

 ┌────────────┬─────────────┬──────────────┬──────────────┐
 │            │             │              │
 ▼            ▼             ▼              ▼
Sensor     Operations     Risk        Emergency
Agent        Agent        Agent         Agent

                      │

                      ▼

               Google Gemini

                      │

                      ▼

              AI Copilot Response
```

---

# 🧠 AI Workflow

When a user asks a question in the Copilot:

```
User Question
      │
      ▼
FastAPI Backend
      │
      ▼
LangGraph Pipeline
      │
      ├── Sensor Agent
      ├── Operations Agent
      ├── Risk Agent
      └── Emergency Agent
      │
      ▼
Structured Plant State
      │
      ▼
Google Gemini
      │
      ▼
Natural Language Response
```

---

# 📁 Project Structure

```
SentinelAI/
│
├── backend/
│   ├── app/
│   │   ├── ai/
│   │   ├── database/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── simulation/
│   │   ├── utils/
│   │   └── websocket/
│   │
│   ├── main.py
│   ├── requirements.txt
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── store/
│   │   └── App.jsx
│   │
│   ├── package.json
│   └── README.md
│
├── docs/
│
└── README.md
```

---

# 🛠️ Technology Stack

## Frontend

- React 18
- Vite
- Tailwind CSS
- Zustand
- Axios
- React Router
- Leaflet
- Plotly.js

---

## Backend

- FastAPI
- SQLModel
- SQLite
- Uvicorn
- WebSockets

---

## Artificial Intelligence

- LangGraph
- Google Gemini
- Google GenAI SDK

---

## Development Tools

- Python
- JavaScript
- VS Code
- Git & GitHub

---

# ⚙️ Installation

## Backend

```bash
cd backend

python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt

uvicorn main:app --reload
```

Backend runs on

```
http://localhost:8000
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend runs on

```
http://localhost:5173
```

---

# 📊 Dashboard Modules

### 🏠 Dashboard

- Overall plant risk
- Zone status
- Active alerts
- Active incidents

---

### 🌡️ Sensors

Live monitoring of

- Temperature
- Gas
- Smoke
- Pressure

across all industrial zones.

---

### 🗺️ Heatmap

Interactive map showing

- Zone locations
- Risk levels

---

### ⚠️ Alerts

Automatically generated safety alerts including

- Gas leaks
- Smoke detection
- High temperature
- Pressure abnormalities

---

### 🚨 Incidents

Tracks

- Critical incidents
- Incident severity
- Operational status

---

### 🤖 AI Copilot

Users can ask questions like

- What is the current plant risk?
- Which zone needs immediate attention?
- Summarize today's incidents.
- What emergency actions should operators take?

The Copilot analyzes the live plant state using the LangGraph multi-agent workflow before generating a response with Google Gemini.

---

# 🔄 Application Workflow

```
Simulation Engine
        │
        ▼
Generate Sensor Readings
        │
        ▼
SQLite Database
        │
        ▼
Generate Alerts
        │
        ▼
Generate Incidents
        │
        ▼
Risk Assessment
        │
        ▼
Frontend Dashboard
        │
        ▼
User asks Copilot
        │
        ▼
LangGraph AI Pipeline
        │
        ▼
Google Gemini
        │
        ▼
Natural Language Response
```

---

# 🎯 Project Objectives

- Improve industrial safety monitoring
- Detect hazardous situations early
- Assist safety operators with AI
- Provide real-time situational awareness
- Recommend emergency response actions
- Demonstrate practical use of Multi-Agent AI in industrial environments

---

# 📸 Screenshots

> Screenshots will be added here after project completion.

- Dashboard
- Sensors
- Heatmap
- Alerts
- Incidents
- AI Copilot

---

# 🚀 Future Enhancements

- IoT sensor integration
- CCTV-based computer vision
- Predictive maintenance
- Voice-enabled Copilot
- Cloud deployment
- Authentication & role management
- Mobile application
- Real industrial SCADA integration

---

# 👥 Team

**ET AI Hackathon 2026**

Team Members

- Mudike Chandrakala
- (Add remaining team members)

---

# 📄 License

This project was developed as part of the **ET AI Hackathon 2026** for educational and demonstration purposes.

---

# ⭐ SentinelAI

**AI-powered Industrial Safety Intelligence using FastAPI, React, LangGraph, WebSockets, SQLite, and Google Gemini.**