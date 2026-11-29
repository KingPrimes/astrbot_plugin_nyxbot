"""收集降级查询中的错误 / Collect service failures for the current tool call only."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass


@dataclass(frozen=True)
class QueryIssue:
    code: str
    message: str
    partial: bool = False


_issues: ContextVar[list[QueryIssue] | None] = ContextVar("nyxbot_query_issues", default=None)


@contextmanager
def collect_query_issues() -> Iterator[list[QueryIssue]]:
    """同一查询的并发子步骤共享记录 / Share diagnostics among children of one query."""
    issues: list[QueryIssue] = []
    token = _issues.set(issues)
    try:
        yield issues
    finally:
        _issues.reset(token)


def report_query_issue(code: str, message: str, *, partial: bool = False) -> None:
    """调用方需要诊断时记录降级原因 / Record a fallback when diagnostics are requested."""
    issues = _issues.get()
    if issues is not None:
        issue = QueryIssue(code, message, partial)
        if issue not in issues:
            issues.append(issue)
