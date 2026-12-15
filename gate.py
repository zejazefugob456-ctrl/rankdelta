import argparse
import json
import sys
from contextlib import ExitStack

from rankdelta import compare


def main():
    parser = argparse.ArgumentParser(description="Fail on lost hits at K")
    parser.add_argument("files", nargs=3, help="truth before after (JSONL)")
    parser.add_argument("-k", type=int, default=5)
    parser.add_argument("--max-lost", type=int, default=0)
    args = parser.parse_args()
    if args.max_lost < 0:
        parser.error("negative loss budget")
    try:
        with ExitStack() as stack:
            a, b, c = [stack.enter_context(open(f, "rb")) for f in args.files]
            result = compare(a, b, c, args.k)
    except (OSError, ValueError, RecursionError) as error:
        print(f"invalid input: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result))
    return int(result["lost"] > args.max_lost)


if __name__ == "__main__":
    sys.exit(main())
