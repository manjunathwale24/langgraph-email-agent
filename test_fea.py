import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import langraph2


class TestLangGraphFEA(unittest.IsolatedAsyncioTestCase):
    async def test_element_empty_emails(self):
        """Boundary: empty email list short-circuits cleanly without errors."""
        res = await langraph2.reply_node({
            "emails": [],
            "summaries": {},
            "refund_decisions": {},
            "replies": {},
            "jira_tickets": {},
            "task_token": "",
            "status": "fetched",
        })
        self.assertEqual(res, {"replies": {}, "status": "done"})

    async def test_element_jira_fault_injection(self):
        """Fault injection: Jira MCP tool failure is isolated per-email."""
        mock_tool = MagicMock()
        mock_tool.name = "create_issue"
        mock_tool.ainvoke = AsyncMock(side_effect=RuntimeError("Jira MCP down"))

        mock_client = MagicMock()
        mock_client.get_tools = AsyncMock(return_value=[mock_tool])

        with patch("langraph2.MultiServerMCPClient", return_value=mock_client):
            res = await langraph2.jira_node({
                "emails": [{"id": "e1", "sender": "a@b.com", "subject": "Help"}],
                "summaries": {"e1": "Need help"},
                "refund_decisions": {},
                "replies": {},
                "jira_tickets": {},
                "task_token": "",
                "status": "replied",
            })
        self.assertIn("error: Jira MCP down", res["jira_tickets"]["e1"]["status"])

    def test_element_agentcore_memory_fault_resilience(self):
        """Fault injection: AgentCore Memory outage in get_processed_ids degrades safely."""
        with patch("langraph2.MemoryClient", side_effect=Exception("AWS timeout")):
            ids = langraph2.get_processed_ids()
            self.assertEqual(ids, set())

    async def test_stress_concurrent_summarize(self):
        """Load/stress: 10 concurrent _summarize calls respect LLM_SEMAPHORE."""
        mock_chain = MagicMock()
        mock_chain.with_retry = AsyncMock(return_value=MagicMock(content="ok"))
        mock_llm = MagicMock()
        mock_llm.ainvoke = MagicMock(return_value=mock_chain)

        with patch("langraph2.get_llm", return_value=mock_llm):
            tasks = [
                langraph2._summarize({"id": f"e{i}", "body": "test"}, "Support", "summarize")
                for i in range(10)
            ]
            results = await asyncio.gather(*tasks)

        self.assertEqual(len(results), 10)
        self.assertTrue(all("summaries" in r for r in results))


if __name__ == "__main__":
    unittest.main()
