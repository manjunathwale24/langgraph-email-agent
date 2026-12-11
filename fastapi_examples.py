import asyncio
from contextlib import asynccontextmanager
import json
import os
import sqlite3
from fastapi import Depends, FastAPI, Form, Header, HTTPException, Response
from langchain_mcp_adapters.client import MultiServerMCPClient
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel

from custom_mail_mcp import send_email
from langraph2 import graph, resume_stepfunction
from rag import add_policy_doc


_notified_jira_keys: set[str] = set()


async def poll_jira_done():
    """Poll Jira via MCP for Done tickets and email the customer."""
    if not os.environ.get("JIRA_URL"):
        return

    client = MultiServerMCPClient(
        {
            "jira": {
                "command": "uvx",
                "args": ["mcp-atlassian"],
                "transport": "stdio",
                "env": {
                    "JIRA_URL": os.environ.get("JIRA_URL", ""),
                    "JIRA_USERNAME": os.environ.get("JIRA_EMAIL", ""),
                    "JIRA_API_TOKEN": os.environ.get("JIRA_API_TOKEN", ""),
                },
            }
        }
    )
    tools = await client.get_tools()
    search_tool = next((t for t in tools if "search" in t.name.lower()), None)
    if not search_tool:
        return

    project_key = os.environ.get("JIRA_PROJECT_KEY", "KAN")
    res = await search_tool.ainvoke({"jql": f"project = {project_key} AND status = Done"})
    for item in res if isinstance(res, list) else []:
        if isinstance(item, dict) and "text" in item:
            try:
                data = json.loads(item["text"])
            except json.JSONDecodeError:
                continue
            issues = data if isinstance(data, list) else data.get("issues", [])
            for issue in issues:
                key = issue.get("key")
                if key and key not in _notified_jira_keys:
                    _notified_jira_keys.add(key)
                    desc = issue.get("fields", {}).get("description", "")
                    customer_email = ""
                    for line in desc.splitlines():
                        if line.startswith("From:"):
                            customer_email = line.split("From:", 1)[1].strip()
                            break

                    intimated = "no"
                    if customer_email and customer_email.lower() != "none":
                        try:
                            send_email(
                                to=customer_email,
                                subject=f"Refund Approved ({key})",
                                body="Hello,\n\nYour refund request has been approved.\n\nBest regards,\nSupport Team",
                            )
                            intimated = "yes"
                        except Exception as exc:
                            print(f"Failed to email {customer_email} for {key}: {exc}")

                    conn = sqlite3.connect("emails.db")
                    conn.execute(
                        "UPDATE processed_emails SET refund_status = 'approved', user_intimated = ? WHERE jira_ticket_id LIKE ?",
                        (intimated, f"%{key}%"),
                    )
                    conn.commit()
                    conn.close()
                    print(f"Jira ticket {key} marked Done (user_intimated={intimated}).")


async def poll_emails_loop():
    """Background loop that checks for new emails and Done Jira tickets every 10s."""
    while True:
        try:
            await graph.ainvoke(
                {
                    "emails": [],
                    "summaries": {},
                    "refund_decisions": {},
                    "replies": {},
                    "jira_tickets": {},
                    "task_token": "",
                    "status": "new",
                }
            )
            await poll_jira_done()
        except Exception as exc:
            print(f"Poll error: {exc}")
        await asyncio.sleep(10)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(poll_emails_loop())
    yield
    task.cancel()


app = FastAPI(title="Email Multi-Agent API", lifespan=lifespan)


def require_api_key(x_api_key: str = Header(default="")):
    """Verify X-API-Key header when API_AUTH_KEY is configured."""
    expected = os.environ.get("API_AUTH_KEY", "")
    if expected and x_api_key != expected:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


class ProcessRequest(BaseModel):
    emails: list[dict] = []
    task_token: str = ""


class PolicyRequest(BaseModel):
    text: str
    category: str = "general"


# 1. Health check for load balancers / ECS / Kubernetes
@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# 2. Trigger the LangGraph workflow via HTTP
@app.post("/emails/process", dependencies=[Depends(require_api_key)])
async def process_emails(req: ProcessRequest):
    result = await graph.ainvoke(
        {
            "emails": req.emails,
            "summaries": {},
            "refund_decisions": {},
            "replies": {},
            "jira_tickets": {},
            "task_token": req.task_token,
            "status": "new",
        }
    )
    return result


# 3. Receive Slack Approve/Reject button click and resume Step Functions
@app.post("/slack/actions")
def slack_actions(payload: str = Form(...)):
    data = json.loads(payload)
    action = data["actions"][0]

    task_token = action["value"]
    approved = action["action_id"] == "approve_refund"

    resume_stepfunction(task_token, approved=approved)
    return {"text": f"Refund {'approved' if approved else 'rejected'}."}


# 4. Add a new company policy to RAG
@app.post("/policies", dependencies=[Depends(require_api_key)])
async def add_policy(req: PolicyRequest):
    await add_policy_doc(req.text, req.category)
    return {"status": "added", "category": req.category}


# 5. Jira Webhook: manager moves ticket to Approved/Done or Rejected on the board
@app.post("/jira/webhook", dependencies=[Depends(require_api_key)])
async def jira_approval_webhook(payload: dict):
    issue = payload.get("issue", {})
    fields = issue.get("fields", {})
    status_name = fields.get("status", {}).get("name", "").lower()
    description = fields.get("description", "")
    subject = fields.get("summary", "Your Request")

    # Extract task_token and customer email from description
    task_token = ""
    customer_email = ""
    for line in description.splitlines():
        if line.startswith("TaskToken:"):
            task_token = line.split("TaskToken:", 1)[1].strip()
        elif line.startswith("From:"):
            customer_email = line.split("From:", 1)[1].strip()

    if status_name in {"approved", "done", "rejected"}:
        labels = [lbl.lower() for lbl in fields.get("labels", [])]
        resolution = (fields.get("resolution") or {}).get("name", "").lower()
        is_rejected = (
            status_name == "rejected"
            or "rejected" in labels
            or resolution in {"won't do", "declined"}
        )
        approved = not is_rejected

        if task_token:
            resume_stepfunction(task_token, approved=approved)

        if customer_email:
            decision_text = "approved" if approved else "rejected"
            send_email(
                to=customer_email,
                subject=f"Re: {subject} - Refund {decision_text.title()}",
                body=f"Hello,\n\nYour refund request has been {decision_text}.\n\nBest regards,\nSupport Team",
            )

        return {"status": "processed", "approved": approved, "notified": customer_email}

    return {"status": "ignored", "jira_status": status_name}
