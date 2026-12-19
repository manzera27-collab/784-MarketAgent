"""Reconcile PARALLAX closed cycles with Session ATR using local CSV data."""
import argparse
import csv
from decimal import Decimal as D, InvalidOperation
from pathlib import Path

BASE = "Lens · closed cycle"
DELTA = "Lens · Session contribution"


def compare(rows):
    cycles = []
    for line, row in enumerate(rows, 2):
        a, b = (str(row[k]).strip() for k in (BASE, DELTA))
        if all(x.lower() in ("", "na", "nan") for x in (a, b)):
            continue
        try:
            net, change = D(a), D(b)
            if not (net.is_finite() and change.is_finite() and change in (0, -net)):
                raise ValueError
        except (ValueError, InvalidOperation):
            raise ValueError(f"line {line} needs a finite pair with delta equal to zero or minus net") from None
        cycles.append((net, change))
    if not cycles:
        raise ValueError("no completed cycles")
    original = sum(x for x, _ in cycles)
    saved = sum((d for _, d in cycles if d > 0), D(0))
    missed = sum((-d for _, d in cycles if d < 0), D(0))
    return dict(cycles=len(cycles), original=original, session=original+saved-missed,
                avoided_losses=saved, missed_gains=missed, delta=saved-missed)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    try:
        with cli.parse_args().file.open(encoding="utf-8-sig", newline="") as src:
            rows = csv.DictReader(src)
            if any((rows.fieldnames or []).count(k) != 1 for k in (BASE, DELTA)):
                cli.error(f"need one column each named {BASE} and {DELTA}")
            for key, value in compare(rows).items():
                print(key, value)
    except (OSError, ValueError) as err:
        cli.error(str(err))
