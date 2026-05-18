from __future__ import annotations

from typing import Protocol

from invariantguard.models import MergeRequestContext


class GitLabMergeRequestClient(Protocol):
    """Boundary for a future GitLab MCP-backed implementation."""

    def fetch_merge_request(self, project_id: str, merge_request_iid: str) -> MergeRequestContext:
        """Return MR title, changed files, diff, CI logs, and metadata."""

    def post_merge_request_comment(self, project_id: str, merge_request_iid: str, body: str) -> None:
        """Post the generated InvariantGuard report as a GitLab MR comment."""


class NotConfiguredGitLabClient:
    def fetch_merge_request(self, project_id: str, merge_request_iid: str) -> MergeRequestContext:
        raise NotImplementedError("GitLab MCP integration is a planned extension point for this MVP")

    def post_merge_request_comment(self, project_id: str, merge_request_iid: str, body: str) -> None:
        raise NotImplementedError("GitLab MCP integration is a planned extension point for this MVP")
