"""Reconcile signed monetary amounts without rounding or floating point."""

import csv, io, re
from collections import defaultdict


def parse(text, key, amount):
    reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
    fields = reader.fieldnames or []
    if (
        len(set(fields)) != len(fields)
        or key == amount
        or not {key, amount} <= set(fields)
    ):
        raise ValueError("Require distinct key and amount columns with unique headers")
    totals = defaultdict(int)
    counts = defaultdict(int)
    for row in reader:
        k = (row[key] or "").strip()
        value = (row[amount] or "").strip()
        if (
            None in row
            or not k
            or not re.fullmatch(r"[+-]?[0-9]{1,25}(?:\.[0-9]{1,2})?", value)
        ):
            raise ValueError(f"Invalid record at line {reader.line_num}")
        whole, _, frac = value.lstrip("+-").partition(".")
        totals[k] += (-1 if value.startswith("-") else 1) * (
            int(whole) * 100 + int(frac.ljust(2, "0"))
        )
        counts[k] += 1
    return totals, counts


def money(cents):
    return ("-" if cents < 0 else "") + f"{abs(cents) // 100}.{abs(cents) % 100:02d}"


def reconcile(
    left: str, right: str, key: str = "id", amount: str = "amount"
) -> dict[str, object]:
    """Compare two CSV strings by key. Delta is left minus right in one currency."""
    a, ac = parse(left, key, amount)
    b, bc = parse(right, key, amount)
    rows = []
    groups = defaultdict(int)
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k, 0), b.get(k, 0)
        reason = (
            "right_only"
            if k not in a
            else "left_only"
            if k not in b
            else "changed"
            if x != y
            else "matched"
        )
        groups[reason] += x - y
        if reason != "matched" or max(ac[k], bc[k]) > 1:
            rows.append(
                dict(
                    key=k,
                    reason=reason,
                    left=money(x),
                    right=money(y),
                    delta=money(x - y),
                    left_rows=ac[k],
                    right_rows=bc[k],
                )
            )
    delta = sum(a.values()) - sum(b.values())
    return dict(
        left=money(sum(a.values())),
        right=money(sum(b.values())),
        delta=money(delta),
        bridge={k: money(v) for k, v in groups.items()},
        balanced=sum(groups.values()) == delta,
        exceptions=rows,
    )


TOOLS = [reconcile]


def main(args):
    from pathlib import Path

    if not 2 <= len(args) <= 4:
        raise ValueError("LEFT.csv RIGHT.csv [KEY [AMOUNT]]")
    return reconcile(
        *(Path(i).read_text(encoding="utf-8-sig") for i in args[:2]), *args[2:]
    )
