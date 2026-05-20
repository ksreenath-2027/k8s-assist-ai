from typing import TypedDict
from langgraph.graph import StateGraph, END
import json
from langchain_groq import ChatGroq
import os 
from tools import ( describe_pod, get_pod_logs,get_pod_events, find_pod )

llm = ChatGroq(
    model_name="llama-3.3-70b-versatile",
    temperature=0
) 
class AgentState(TypedDict):
    app_name: str
    pod_name: str
    diagnosis: str 
    logs:str 
    events: str
    analysis: str 

def pod_lookup_node(state):
    print(
        "\n Running pod lookup node"
    )
    pod = find_pod.invoke(
        {
            "app_name": state["app_name"]
        }
    )
    
    return {
        "pod_name" : pod
    }

def describe_node(state):
    print("\nRunning describe node")
    
    result = describe_pod.invoke(
        {
            "pod_name": state["pod_name"]
        }
    )
    data = json.loads(result)

    diagnosis = (
        data["container_status"]
        ["waiting"]
        ["reason"]
    )
    return { "diagnosis": diagnosis}

def logs_node(state):
    print("\nRunning logs node")
    logs = get_pod_logs.invoke(
        {
            "pod_name" : state["pod_name"]
        }
    )
    return { "logs": logs }

def route_node(state):
    diagnosis= state.get("diagnosis","")

    print(
        f"\n Routing:: {diagnosis}"
    )

    if diagnosis == "CrashLoopBackOff":
        return "logs"
    elif diagnosis == "ImagePullBackOff":
        return "events"
    
    return END

def events_node(state):

    print(
        "\nRunning events node"
    )

    events=get_pod_events.invoke(
        {
            "pod_name":
            state["pod_name"]
        }
    )

    return {
        "events":events
    }

def analysis_node(state):
    print("\nRunning analysis node")

    prompt=f"""
You are a Kubernetes SRE.

Facts:

Diagnosis:
{state["diagnosis"]}

Logs:
{state.get("logs","")}

Events:
{state.get("events","")}

Rules:

Only use facts.

If evidence clearly identifies a cause,
do not say "Need more evidence"

If evidence is insufficient,
say:
Need more evidence

Keep under 4 lines

Format:

Issue:
Likely Cause:
Remediation:
"""
    response = llm.invoke(prompt)

    return {
        "analysis": response.content
    }

workflow =  StateGraph(AgentState)

workflow.add_node(
    "describe",
    describe_node
)

workflow.add_node(
    "logs",
    logs_node
)
workflow.add_node(
    'analysis',
    analysis_node
)
workflow.add_node(
    "events",
    events_node
)
workflow.add_node(
    "pod_lookup",
    pod_lookup_node
)

workflow.set_entry_point("pod_lookup")

workflow.add_conditional_edges(
    "describe",
    route_node, 
    {
        "logs": "logs",
        "events": "events",
        END: END
    }
)
workflow.add_edge(
    "pod_lookup",
    "describe"
)

workflow.add_edge(
    "logs",
    "events"
)

workflow.add_edge(
    "events",
    "analysis"
)



graph = workflow.compile()

if __name__ == "__main__":

    result = graph.invoke(
        {
            "app_name":"broken-app"
        }
    )

    print(result)