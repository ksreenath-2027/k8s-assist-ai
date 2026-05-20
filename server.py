from fastapi import FastAPI
from pydantic import BaseModel

from graph_app import graph

app = FastAPI()

class InvestigateRequest(BaseModel):
    app_name: str

@app.post("/investigate")
def investigate(request: InvestigateRequest):
    result = graph.invoke(
        {
            "app_name" : request.app_name
            }
    )
    return {
        "app" : result["app_name"],
        "pod_name" : result["pod_name"],
        "diagnosis" : result["diagnosis"],
        "analysis" : result["analysis"]
    }

