from __future__ import annotations

from invariantguard.models import InvariantStatus, ReviewResult


def render_markdown_report(result: ReviewResult) -> str:
    status = result.status_label
    check = result.check
    details = check.details

    lines = [
        "## InvariantGuard Report",
        "",
        f"Status: {status}",
        "",
        f"Detected system: {result.plan.domain.value}",
        f"Selected invariant: {result.plan.invariant_name}",
        f"Planner reason: {result.plan.reason}",
        "",
        "Evidence:",
        f"- Observed {check.unit}: {check.observed_value:.6g}",
        f"- Threshold: {check.threshold:.6g}",
    ]

    for key, value in details.items():
        if isinstance(value, float):
            lines.append(f"- {key}: {value:.6g}")
        else:
            lines.append(f"- {key}: {value}")

    lines.extend(
        [
            "",
            f"CI summary: {result.ci_summary}",
            "",
            f"Diagnosis: {result.diagnosis}",
            "",
            f"Suggested fix: {result.suggested_fix}",
            "",
            f"Recommended CI test: {result.recommended_test}",
        ]
    )

    if check.status == InvariantStatus.FAILED:
        lines.append("")
        lines.append("Merge recommendation: block until the invariant is fixed or explicitly waived by a domain owner.")

    return "\n".join(lines)
