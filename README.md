# Kubernetes AI Incident Responder (v1)

AI-powered Kubernetes incident investigation system using LangGraph, LangChain, FastAPI, and Kubernetes tools.

This project simulates how an SRE assistant can automatically investigate Kubernetes failures using workflows instead of a simple chatbot approach.

## Current Goal

Build an autonomous Kubernetes incident-response system that can:

- Detect Kubernetes failures
- Collect evidence automatically
- Route investigation steps dynamically
- Analyze failures using LLMs
- Expose API endpoints for future Prometheus integration

---

## Tech Stack

- Python
- LangGraph
- LangChain
- Groq 
- FastAPI
- Kubernetes (kind)
- kubectl tools

---

## Architecture

User 
    ↓
FastAPI
    ↓
LangGraph Workflow
    ↓
Pod Lookup
    ↓
Describe Pod
    ↓
Conditional Routing
    ↓
Logs / Events
    ↓
LLM Analysis
    ↓
Incident Diagnosis

---

## Current Workflow

Input:

```json
{
   "app_name":"broken-app"
}