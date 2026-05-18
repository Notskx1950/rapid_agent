from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from invariantguard.models import MergeRequestContext


def load_local_merge_request(path: str | Path) -> MergeRequestContext:
    data: dict[str, Any] = json.loads(Path(path).read_text(encoding="utf-8"))
    return MergeRequestContext(
        title=data.get("title", ""),
        description=data.get("description", ""),
        changed_files=tuple(data.get("changed_files", [])),
        diff=data.get("diff", ""),
        ci_log=data.get("ci_log", ""),
        source=str(path),
        metadata=data.get("metadata", {}),
    )
