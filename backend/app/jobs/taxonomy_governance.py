"""GRIL taxonomy ops: quarterly review, retirement scan, formula sign-off, status.

  python -m app.jobs.taxonomy_governance status
  python -m app.jobs.taxonomy_governance review --by analyst:nv --note "Q3 lookback"
  python -m app.jobs.taxonomy_governance retirements
  python -m app.jobs.taxonomy_governance unsigned
  python -m app.jobs.taxonomy_governance signoff --metric gross_profit --by accounting:rk
  python -m app.jobs.taxonomy_governance publish-guard

Does not move published GCI levels.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional


def main(argv: Optional[List[str]] = None) -> int:
    from app.services import taxonomy_governance as tg

    p = argparse.ArgumentParser(description="GRIL taxonomy governance ops")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Taxonomy formalisation and sign-off dashboard")
    sub.add_parser("retirements", help="List 8-quarter retirement candidates")
    sub.add_parser("unsigned", help="Metrics lacking formula-link sign-off")
    sub.add_parser("publish-guard", help="Assert extended GRIL / Qual 80-20 stay off publish path")

    rev = sub.add_parser("review", help="Record a quarterly taxonomy review")
    rev.add_argument("--by", required=True)
    rev.add_argument("--note", default="")
    rev.add_argument("--lookback-quarters", type=int, default=4)

    so = sub.add_parser("signoff", help="Accounting reviewer formula-link sign-off")
    so.add_argument("--metric", required=True)
    so.add_argument("--by", required=True)
    so.add_argument("--note", default="")

    args = p.parse_args(argv)

    if args.cmd == "status":
        print(json.dumps(tg.taxonomy_status(), indent=2))
        return 0
    if args.cmd == "retirements":
        print(json.dumps({"candidates": tg.retirement_candidates()}, indent=2))
        return 0
    if args.cmd == "unsigned":
        rows = tg.unsigned_formula_metrics()
        print(json.dumps({"count": len(rows), "metrics": rows}, indent=2))
        return 0
    if args.cmd == "publish-guard":
        guard = tg.publish_path_gril_safe()
        print(json.dumps(guard, indent=2))
        return 0 if guard.get("ok") else 2
    if args.cmd == "review":
        print(json.dumps(tg.record_quarterly_review(by=args.by, note=args.note, lookback_quarters=args.lookback_quarters), indent=2))
        return 0
    if args.cmd == "signoff":
        print(json.dumps(tg.record_formula_signoff(args.metric, by=args.by, note=args.note), indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
