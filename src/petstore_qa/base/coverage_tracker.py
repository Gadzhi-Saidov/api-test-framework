"""Swagger coverage tracker: remembers which (method, path template, status code) the tests have called.

Every pytest-xdist worker writes its own JSON file; scripts/swagger_coverage.py merges them
and compares the result with the OpenAPI spec of the service.
"""

import json
import os
import threading
from collections import Counter
from pathlib import Path


class CoverageTracker:
    def __init__(self) -> None:
        self._calls: Counter[tuple[str, str, int]] = Counter()
        self._lock = threading.Lock()

    def track(self, method: str, path: str, status: int) -> None:
        with self._lock:
            self._calls[(method.upper(), path, status)] += 1

    def dump(self, directory: str) -> Path | None:
        if not self._calls:
            return None
        out_dir = Path(directory)
        out_dir.mkdir(parents=True, exist_ok=True)
        worker = os.getenv("PYTEST_XDIST_WORKER", "main")
        out_file = out_dir / f"calls-{worker}.json"
        rows = [{"method": m, "path": p, "status": s, "count": c} for (m, p, s), c in sorted(self._calls.items())]
        out_file.write_text(json.dumps(rows, indent=2))
        return out_file


tracker = CoverageTracker()
