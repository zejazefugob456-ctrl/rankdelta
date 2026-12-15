import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from rankdelta import compare


def run_case(*data):
    return compare(io.BytesIO(data[0]), io.BytesIO(data[1]), io.BytesIO(data[2]), 1)


class Tests(unittest.TestCase):
    def test_invalid(self):
        good = b'["a",["x"]]\n'
        for bad in [
            b"",
            good * 2,
            b"null",
            b"\xff",
            b'["a",["x","x"]]',
            b'["b",[]]',
            b'["a",[1]]',
            b" " * 1048577,
            b'["a",[]]',
        ]:
            with self.subTest(size=len(bad)), self.assertRaises(ValueError):
                run_case(bad, good, good)

    def test_pairs(self):
        gold = b'["a",["x","y"]]\n["b",["y"]]'
        old = b'["a",["y"]]\n["b",[]]'
        new = b'["a",["z","x"]]\n["b",["y"]]'
        r = run_case(gold, old, new)
        self.assertEqual((r["lost_ids"], r["gained"]), (["a"], 1))


class CLI(unittest.TestCase):
    def test_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            a.write_bytes(b'["q",["x"]]')
            b.write_bytes(b'["q",[]]')
            for code, extra in [(0, ["--max-lost", "1"]), (1, []), (2, ["-k", "0"])]:
                out = subprocess.run(
                    [sys.executable, "-B", "gate.py", a, a, b, *extra],
                    check=False,
                    capture_output=True,
                )
                self.assertEqual(out.returncode, code)

    def test_random(self):
        import json
        import random

        rng = random.Random(42)
        data = [[rng.sample(range(15), n) for n in (2, 10, 10)] for _ in range(1000)]
        for k in range(1, 11):
            streams = [
                io.BytesIO(
                    b"".join(
                        json.dumps([str(i + 1000), list(map(str, r[j]))]).encode()
                        + b"\n"
                        for i, r in enumerate(data)
                    )
                )
                for j in range(3)
            ]
            expected = [
                str(i + 1000)
                for i, (g, a, b) in enumerate(data)
                if set(g) & set(a[:k]) and not set(g) & set(b[:k])
            ]
            r = compare(streams[0], streams[1], streams[2], k)
            self.assertEqual((r["lost"], r["lost_ids"]), (len(expected), expected[:20]))
