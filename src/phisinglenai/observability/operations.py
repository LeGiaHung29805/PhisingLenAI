"""Bounded operation labels. Never use a path or resource ID as a metric label."""

import re

ADMIN = {
    ("GET", "knowledge/gaps"): "admin_gaps",
    ("GET", "access"): "admin_access",
    ("GET", "users"): "admin_users",
    ("PATCH", "users/{id}/state"): "admin_state",
    ("PUT", "users/{id}/roles"): "admin_roles",
    ("POST", "users/{id}/proposals"): "admin_propose",
    ("GET", "feedback"): "admin_feedback",
    ("POST", "feedback/{id}/review"): "admin_review",
    ("GET", "monitoring/summary"): "admin_summary",
    ("GET", "monitoring/traces"): "admin_search",
    ("GET", "monitoring/compare"): "admin_compare",
    ("GET", "agentops"): "admin_agentops",
    ("GET", "llmops"): "admin_llmops",
    ("GET", "monitoring/incidents"): "admin_incidents",
    ("POST", "monitoring/incidents/{id}/transition"): "admin_transition",
    ("GET", "monitoring/controls"): "admin_controls",
    ("POST", "monitoring/controls"): "admin_isolate",
    ("GET", "audit-events"): "admin_audit",
    ("GET", "ml/runs"): "admin_runs",
    ("GET", "monitoring/quality"): "admin_quality",
    ("POST", "monitoring/exports"): "admin_export",
    ("GET", "monitoring/exports/{id}"): "admin_export_status",
    ("GET", "monitoring/exports/{id}/download"): "admin_download",
}


def operation_for(method: str, path: str) -> str:
    relative = path.removeprefix("/api/v1/admin/")
    # Normalize an ID only in the two positions that have an ID in the route map.
    relative = re.sub(
        r"^((?:users|feedback|monitoring/(?:incidents|exports))/)[^/]+(?=/|$)", r"\1{id}", relative
    )
    return ADMIN.get((method, relative), "unknown")
