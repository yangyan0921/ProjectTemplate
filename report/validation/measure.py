from pathlib import Path
import sys
import json
import time
import statistics
import tempfile
import platform

sys.path.insert(0, str(Path.cwd()))
from catalog import Catalog

sizes = {}
for name in [
    "catalog.py",
    "cli.py",
    "policy.py",
    "server.py",
    "circulation.py",
    "web/app.js",
    "web/i18n.js",
]:
    sizes[name] = sum(
        1
        for line in Path(name).read_text(encoding="utf8").splitlines()
        if line.strip() and not line.strip().startswith(("#", "//"))
    )
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "data.json"
    f.write_text(
        json.dumps(
            [
                dict(
                    id=f"X{i:05d}",
                    title=f"Accessible Catalog Topic {i:05d}",
                    author=f"Author {i % 80}",
                    subject=f"Subject {i % 20}",
                    isbn=f"978{i:010d}",
                    year=2024,
                    total_copies=2,
                    available_copies=1,
                )
                for i in range(10000)
            ]
        ),
        encoding="utf8",
    )
    catalog = Catalog(f.with_suffix(".db"))
    catalog.import_json(f)
    result = {
        "python": platform.python_version(),
        "os": platform.platform(),
        "source_counts": sizes,
    }
    groups = [
        ("single", [f"Topic {i:05d}" for i in range(0, 10000, 100)], 1),
        ("subject", [f"Subject {i % 10 + 10}" for i in range(100)], 500),
        ("common", ["Accessible"] * 100, 10000),
    ]
    for name, qs, hits in groups:
        for q in qs[:10]:
            catalog.search(q)
        ts = []
        for q in qs:
            t = time.perf_counter()
            records, total = catalog.search(q)
            ts.append((time.perf_counter() - t) * 1000)
            assert total == hits and len(records) == min(50, hits)
        result[name] = {
            "hits": hits,
            "median": statistics.median(ts),
            "p95": sorted(ts)[94],
            "max": max(ts),
            "ms": ts,
        }
    print(json.dumps(result, indent=2))
