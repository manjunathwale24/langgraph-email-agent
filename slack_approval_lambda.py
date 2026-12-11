import json
import os
import urllib.parse
import urllib.request

from langraph2 import resume_stepfunction

SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL", "")


def sns_to_slack_handler(event: dict, context=None) -> dict:
    """Triggered by SNS: posts a Slack message with Approve/Reject buttons."""
    for record in event.get("Records", []):
        msg = json.loads(record["Sns"]["Message"])
        slack_payload = {
            "text": f"Refund Approval Needed from {msg.get('sender')}",
            "blocks": [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": (
                            f"*Refund Approval Needed*\n"
                            f"*From:* {msg.get('sender')}\n"
                            f"*Evaluation:* {msg.get('evaluation')}"
                        ),
                    },
                },
                {
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "Approve"},
                            "style": "primary",
                            "action_id": "approve_refund",
                            "value": msg.get("task_token", ""),
                        },
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "Reject"},
                            "style": "danger",
                            "action_id": "reject_refund",
                            "value": msg.get("task_token", ""),
                        },
                    ],
                },
            ],
        }

        req = urllib.request.Request(
            SLACK_WEBHOOK_URL,
            data=json.dumps(slack_payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req)

    return {"statusCode": 200}


def slack_action_handler(event: dict, context=None) -> dict:
    """Triggered by API Gateway when a manager clicks Approve/Reject in Slack."""
    body = urllib.parse.parse_qs(event.get("body", ""))
    payload = json.loads(body["payload"][0])
    action = payload["actions"][0]

    task_token = action["value"]
    approved = action["action_id"] == "approve_refund"

    resume_stepfunction(task_token, approved=approved)

    return {
        "statusCode": 200,
        "body": json.dumps({"text": f"Refund {'approved' if approved else 'rejected'}."}),
    }
