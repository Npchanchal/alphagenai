"""Deliver queued email, SMS, browser alerts, and due daily or weekly notes.

python -m app.jobs.dispatch_notifications

Retries a row that failed, up to three attempts. Does not read a filing host
and does not write a GCI.
"""

from __future__ import annotations

import json
import sys
from typing import List, Optional

from app.services.notifications import dispatch, queue_due_digests


def main(argv: Optional[List[str]] = None) -> int:
    del argv
    queued = queue_due_digests()
    report = dispatch(retry=True)
    report["digests"] = len(queued)
    json.dump(report, sys.stdout)
    sys.stdout.write("\n")
    return 0 if report.get("failed", 0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
