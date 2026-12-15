import json
import tempfile
import time
from pathlib import Path

from rankdelta import compare

with tempfile.TemporaryDirectory() as folder:
    paths = [Path(folder) / name for name in ("truth", "before", "after")]
    for j, path in enumerate(paths):
        with path.open("w", encoding="utf8") as f:
            for i in range(100000):
                hit = j == 0 or (i + j) % 10 != 0
                print(json.dumps([f"q{i:06}", ["a" if hit else "b"]]), file=f)
    with paths[0].open("rb") as g, paths[1].open("rb") as a, paths[2].open("rb") as b:
        start = time.perf_counter()
        r = compare(g, a, b, 1)
        elapsed = time.perf_counter() - start
        assert [r[x] for x in ("lost", "gained", "stable_hit", "stable_miss")] == [
            10000,
            10000,
            80000,
            0,
        ]
        print(r, round(elapsed, 3))
