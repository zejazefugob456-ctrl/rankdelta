"""Paired retrieval regression gate for frozen, ordered evaluation sets."""

import json
from itertools import zip_longest


def rows(stream):
    previous = ""
    while line := stream.readline(1048577):
        if len(line) > 1048576:
            raise ValueError("line too long")
        row = json.loads(line.decode("utf8"))
        if type(row) is not list or len(row) != 2:
            raise ValueError("expected [query_id, document_ids]")
        key, docs = row
        if type(docs) is not list or not all(
            type(v) is str and v.strip() and v.isprintable() and len(v) <= 256
            for v in [key, *docs]
        ):
            raise ValueError("invalid identifier or ranking")
        if key <= previous or len(set(docs)) != len(docs):
            raise ValueError("unordered keys or duplicate documents")
        previous = key
        yield key, docs


def compare(truth, before, after, k):
    if type(k) is not int or k < 1:
        raise ValueError("positive k required")
    counts = {"lost": 0, "gained": 0, "stable_hit": 0, "stable_miss": 0}
    examples: list[str] = []
    total = 0
    for total, group in enumerate(zip_longest(*map(rows, (truth, before, after))), 1):
        if None in group or len({r[0] for r in group}) != 1:
            raise ValueError(f"misaligned at row {total}")
        (key, gold), (_, old), (_, new) = group
        if not gold:
            raise ValueError(f"empty labels at row {total}")
        labels = set(gold)
        a, b = (not labels.isdisjoint(rank[:k]) for rank in (old, new))
        state = (("stable_miss", "gained"), ("lost", "stable_hit"))[a][b]
        counts[state] += 1
        if state == "lost" and len(examples) < 20:
            examples.append(key)
    if not total:
        raise ValueError("empty dataset")
    return dict(k=k, queries=total, lost_ids=examples, **counts)
