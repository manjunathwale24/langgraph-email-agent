from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

COMPANY_POLICIES = [
    Document(
        page_content=(
            "Refund Policy: Customers are eligible for a full refund within 30 days of purchase "
            "if they have not exceeded 10,000 API calls. Refunds after 30 days require manager approval."
        ),
        metadata={"category": "billing"},
    ),
    Document(
        page_content=(
            "Support SLA: Critical production outages (P1) receive a response within 1 hour. "
            "Standard support tickets (P2/P3) are answered within 24 business hours."
        ),
        metadata={"category": "support"},
    ),
    Document(
        page_content=(
            "Sales & Enterprise Pricing: Teams of 10+ seats qualify for a 20% annual discount. "
            "Custom SLAs and dedicated support are available on the Enterprise plan."
        ),
        metadata={"category": "sales"},
    ),
]


class LocalPolicyRetriever(BaseRetriever):
    """Fast, zero-API-dependency keyword retriever for company policies."""

    k: int = 2

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        terms = set(query.lower().split())
        scored = sorted(
            COMPANY_POLICIES,
            key=lambda doc: sum(1 for t in terms if t in doc.page_content.lower()),
            reverse=True,
        )
        return scored[: self.k]


async def aget_policy_retriever(k: int = 2) -> LocalPolicyRetriever:
    return LocalPolicyRetriever(k=k)


MAX_POLICY_CHARS = 2000
MAX_POLICIES = 100


async def add_policy_doc(text: str, category: str = "general") -> None:
    """Add a new policy document to the in-memory policy list (bounded)."""
    if len(COMPANY_POLICIES) >= MAX_POLICIES:
        raise ValueError("Policy limit reached.")
    COMPANY_POLICIES.append(
        Document(page_content=text[:MAX_POLICY_CHARS], metadata={"category": category})
    )
