import subprocess
from langchain_core.tools import tool
import json

@tool
def get_pods() -> str:
    """
    Get Kubernetes pod list.
    Use when user asks about pods in cluster.
    """

    result = subprocess.run(
        ["kubectl", "get", "pods", "-A"],
        capture_output=True,
        text=True
    )

    return result.stdout

@tool
def get_pod_logs(
        pod_name:str
)->str:
    """
    Get recent logs from Kubernetes pod.

    Use for CrashLoopBackOff
    or startup failures.

    Input:
    pod name only
    """

    namespace="default"

    result=subprocess.run(
        [
            "kubectl",
            "logs",
            pod_name,
            "-n",
            namespace,
            "--tail",
            "20"
        ],
        capture_output=True,
        text=True
    )

    if result.returncode !=0:
        return result.stderr

    return result.stdout


@tool
def describe_pod(
        pod_name:str
)->str:
    """
    Describe Kubernetes pod in default namespace.

    Input should only be pod name.
    Example:
    broken-app-58fdf569f9-4m5q6
    """

    namespace="default"

    result=subprocess.run(
        [
            "kubectl",
            "get",
            "pod",
            pod_name,
            "-n",
            namespace,
            "-o",
            "json"
        ],
        capture_output=True,
        text=True
    )

    if result.returncode !=0:
        return result.stderr

    pod=json.loads(result.stdout)

    status=pod["status"]

    summary={

        "phase":status.get("phase"),

        "container_status":
        status["containerStatuses"][0]["state"],

        "restart_count":
        status["containerStatuses"][0]["restartCount"],

        "ready":
        status["containerStatuses"][0]["ready"]
    }

    return json.dumps(summary,indent=2)

@tool
def get_pod_events(
        pod_name:str
)->str:
    """
    Get pod events.
    """

    result=subprocess.run(
        [
            "kubectl",
            "describe",
            "pod",
            pod_name
        ],
        capture_output=True,
        text=True
    )

    if result.returncode !=0:
        return result.stderr

    output=result.stdout

    if "Events:" in output:
        return output.split(
            "Events:"
        )[-1]

    return "No events found"

@tool
def find_pod(app_name: str) -> str:
    """
    Find pod by application name.

    Example:
    broken-app
    crash-app
    """

    result = subprocess.run(
        [
            "kubectl",
            "get",
            "pods",
            "-o",
            "json"
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return result.stderr

    data = json.loads(
        result.stdout
    )

    for pod in data["items"]:

        labels = pod["metadata"].get(
            "labels",
            {}
        )

        if labels.get(
            "app"
        ) == app_name:

            return pod[
                "metadata"
            ]["name"]

    return "NOT_FOUND"

