from typing import TypedDict, Any
class BusinessState(TypedDict, total=False):
    question: str
    complexity: str
    plan: list[str]
    findings: list[dict[str, Any]]
    draft: str
    critique: str
    final_answer: str
    replans: int
    errors: list[str]
