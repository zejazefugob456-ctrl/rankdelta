# RankDelta | 检索退步检查
Python 3.12, standard library only. Compare two frozen retrieval runs on identical judgments. Hit = any labeled document in top K. No model inference or network.
固定同一批问题、语料、标注和权限。每行 [问题编号, 文档编号列表]，UTF-8 无 BOM，按问题编号严格升序。标注至少一个，检索可空。仅用匿名编号。
Each file contains JSONL arrays like ["q001",["d1","d2"]]. Strict Unicode code point order by query ID. Unique ranked documents per row. Printable nonblank string IDs up to 256 characters. Maximum 1 MiB per line including newline. Use local immutable files.

    python -B -m unittest
    python -B bench.py
    python gate.py truth.jsonl before.jsonl after.jsonl -k 1 --max-lost 0

Exit 0 within budget, 1 lost hits above budget, 2 invalid input. Block on all nonzero exits. Only first 20 lost query IDs emitted. Streamed in lockstep. Limit access to logs.
退出码 0 通过，1 超预算，2 输入有误。默认 K=5，允许丢失 0 条。最多展示前 20 个丢失编号。不能判断答案质量、标注准确性或窗口内排序变化。
Synthetic benchmark / 合成基准 (Windows Python 3.12, single warm run, excludes fixture generation): 100000 queries K=1, 0.491 s, 80000 stable hits, 10000 lost, 10000 gained, 0 stable misses. No inference cost measured. Verify lost IDs against source judgments before deployment.
