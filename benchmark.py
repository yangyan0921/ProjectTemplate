"""Repeatable synthetic 10,000-record search benchmark."""

from __future__ import annotations

import json
import platform
import statistics
import tempfile
import time
from pathlib import Path

from catalog import Catalog


def run():
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        data = [
            {
                "id": f"X{i:05d}",
                "title": f"Accessible Catalog Topic {i:05d}",
                "author": f"Author {i % 80}",
                "subject": f"Subject {i % 20}",
                "isbn": f"978{i:010d}",
                "year": 2024,
                "total_copies": 2,
                "available_copies": 1,
            }
            for i in range(10_000)
        ]
        fixture = folder / "fixture.json"
        fixture.write_text(json.dumps(data), encoding="utf-8")
        catalog = Catalog(folder / "benchmark.sqlite3")
        catalog.import_json(fixture)
        queries = [f"Topic {i:05d}" for i in range(0, 10_000, 100)]
        for query in queries[:10]:
            catalog.search(query)
        times = []
        for query in queries:
            start = time.perf_counter()
            records, total = catalog.search(query)
            times.append((time.perf_counter() - start) * 1000)
            if total != 1 or records[0].title.endswith(query[-5:]) is False:
                raise RuntimeError("Benchmark query returned an unexpected result")
        times.sort()
        result = {
            "records": 10_000,
            "warmup_queries": 10,
            "measured_queries": len(times),
            "p95_ms_nearest_rank": times[94],
            "median_ms": statistics.median(times),
            "max_ms": max(times),
            "platform": platform.platform(),
            "python": platform.python_version(),
            "data": "synthetic",
        }
        print(json.dumps(result, indent=2))
        return result


if __name__ == "__main__":
    run()
