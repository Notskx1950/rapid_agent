from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Domain(str, Enum):
    HEAT = "heat_equation"
    ORBIT = "orbital_mechanics"
    WAVE = "wave_equation"
    UNKNOWN = "unknown"


class InvariantStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass(frozen=True)
class MergeRequestContext:
    title: str
    description: str
    changed_files: tuple[str, ...]
    diff: str
    ci_log: str = ""
    source: str = "local_fixture"
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def searchable_text(self) -> str:
        return "\n".join(
            [
                self.title,
                self.description,
                "\n".join(self.changed_files),
                self.diff,
                self.ci_log,
            ]
        ).lower()


@dataclass(frozen=True)
class CheckPlan:
    domain: Domain
    invariant_name: str
    reason: str
    scenario: str


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: InvariantStatus
    observed_value: float
    threshold: float
    unit: str
    details: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return self.status == InvariantStatus.PASSED

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status.value,
            "observed_value": self.observed_value,
            "threshold": self.threshold,
            "unit": self.unit,
            "details": self.details,
        }


@dataclass(frozen=True)
class ReviewResult:
    plan: CheckPlan
    check: CheckResult
    diagnosis: str
    suggested_fix: str
    recommended_test: str
    ci_summary: str

    @property
    def status_label(self) -> str:
        if self.check.status == InvariantStatus.PASSED:
            return "Passed physics-aware check"
        if self.check.status == InvariantStatus.FAILED:
            return "Failed physics-aware check"
        return "Skipped physics-aware check"

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.check.status.value,
            "domain": self.plan.domain.value,
            "invariant": self.plan.invariant_name,
            "reason": self.plan.reason,
            "scenario": self.plan.scenario,
            "check": self.check.to_dict(),
            "diagnosis": self.diagnosis,
            "suggested_fix": self.suggested_fix,
            "recommended_test": self.recommended_test,
            "ci_summary": self.ci_summary,
        }
