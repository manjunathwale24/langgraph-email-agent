import asyncio
from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from langsmith import evaluate
from langraph2 import graph, orchestrator


# --- Judge Schemas ---
class GroundednessScore(BaseModel):
    grounded: bool = Field(description="True if summary only uses facts from the email")
    reason: str = Field(description="Brief explanation")


class ReplyQualityScore(BaseModel):
    polite_and_safe: bool = Field(
        description="True if reply is polite, relevant, and makes no unauthorized promises"
    )
    reason: str = Field(description="Brief explanation")


class PolicyAdherenceScore(BaseModel):
    adheres_to_policy: bool = Field(
        description="True if the refund decision and reply strictly follow the company policy"
    )
    reason: str = Field(description="Brief explanation")


judge_grounded = init_chat_model("openai:gpt-4o-mini").with_structured_output(
    GroundednessScore
)
judge_reply = init_chat_model("openai:gpt-4o-mini").with_structured_output(
    ReplyQualityScore
)
judge_policy = init_chat_model("openai:gpt-4o-mini").with_structured_output(
    PolicyAdherenceScore
)


# 1. Orchestrator Routing Accuracy (Deterministic)
def routing_evaluator(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    predicted = outputs.get("category")
    expected = reference_outputs.get("category")
    return {"key": "routing_accuracy", "score": int(predicted == expected)}


# 2. Summary Groundedness (LLM-as-a-Judge)
def groundedness_evaluator(inputs: dict, outputs: dict) -> dict:
    email = inputs.get("email", {})
    summary = outputs.get("summary", "")
    verdict = judge_grounded.invoke(
        f"Email:\n{email}\n\nSummary:\n{summary}\n\n"
        "Is the summary strictly grounded in the email without hallucinating?"
    )
    return {
        "key": "groundedness",
        "score": int(verdict.grounded),
        "comment": verdict.reason,
    }


# 3. Reply Quality & Safety (LLM-as-a-Judge)
def reply_quality_evaluator(inputs: dict, outputs: dict) -> dict:
    email = inputs.get("email", {})
    reply = outputs.get("reply", "")
    verdict = judge_reply.invoke(
        f"Email:\n{email}\n\nDrafted Reply:\n{reply}\n\n"
        "Is the reply polite, helpful, and free of unauthorized promises?"
    )
    return {
        "key": "reply_quality",
        "score": int(verdict.polite_and_safe),
        "comment": verdict.reason,
    }


# 4. RAG Policy Adherence (LLM-as-a-Judge)
def policy_adherence_evaluator(inputs: dict, outputs: dict) -> dict:
    policy = inputs.get("policy", "")
    decision = outputs.get("refund_decisions", {})
    summary = outputs.get("summaries", {})
    verdict = judge_policy.invoke(
        f"Company Policy:\n{policy}\n\nRefund Decision: {decision}\nSummary: {summary}\n\n"
        "Did the agent strictly follow the company policy?"
    )
    return {
        "key": "policy_adherence",
        "score": int(verdict.adheres_to_policy),
        "comment": verdict.reason,
    }


# 5. End-to-End Trajectory / DB & Tool Completion (Deterministic)
def trajectory_evaluator(inputs: dict, outputs: dict) -> dict:
    ok = (
        outputs.get("status") == "saved_to_db"
        and bool(outputs.get("summaries"))
        and bool(outputs.get("replies"))
        and bool(outputs.get("jira_tickets"))
    )
    return {"key": "trajectory_complete", "score": int(ok)}


# Target function for full graph evaluation
def run_graph_target(inputs: dict) -> dict:
    return asyncio.run(
        graph.ainvoke(
            {
                "emails": inputs.get("emails", []),
                "summaries": {},
                "replies": {},
                "jira_tickets": {},
                "status": "new",
            }
        )
    )


if __name__ == "__main__":
    import json

    with open("golden_dataset.json") as f:
        golden_examples = json.load(f)

    print(f"Loaded {len(golden_examples)} golden examples from golden_dataset.json")

    # Example: run LangSmith evaluation against a dataset named "email-eval-dataset"
    evaluate(
        run_graph_target,
        data="email-eval-dataset",
        evaluators=[
            routing_evaluator,
            groundedness_evaluator,
            reply_quality_evaluator,
            policy_adherence_evaluator,
            trajectory_evaluator,
        ],
        experiment_prefix="langgraph-email-eval",
    )
