import asyncio
import time
from locust import User, task, between
from langraph2 import graph


class LangGraphUser(User):
    wait_time = between(1, 3)

    @task
    def run_email_workflow(self):
        start_time = time.perf_counter()
        exception = None
        try:
            asyncio.run(
                graph.ainvoke(
                    {
                        "emails": [],
                        "summaries": {},
                        "replies": {},
                        "jira_tickets": {},
                        "status": "new",
                    }
                )
            )
        except Exception as exc:
            exception = exc

        elapsed_ms = (time.perf_counter() - start_time) * 1000
        self.environment.events.request.fire(
            request_type="LangGraph",
            name="email_workflow",
            response_time=elapsed_ms,
            response_length=0,
            exception=exception,
        )
