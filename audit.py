"""Offline audit for one 784 MarketAgent Extended alert stream. Python 3.10+."""
import argparse
import json
from decimal import Decimal as D, InvalidOperation
from pathlib import Path


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, D)):
        raise ValueError("expected a JSON number")
    result = D(str(value))
    if not result.is_finite():
        raise ValueError("non-finite number")
    return result


def audit(rows, product, cost, extra=D(0)):
    """Assume one complete stream per run, starting flat. Cost is per leg."""
    fx = product == "parallax"
    metric = "net_pips" if fx else "net_pct"
    if product not in ("parallax", "orbital") or min(cost, extra) < 0:
        raise ValueError("check product and nonnegative costs")
    closed, prices = [], []
    symbol = ticket = side = None
    last, previous = -1, None
    for line, item in enumerate(rows, 1):
        try:
            e = json.loads(item, parse_float=D)
            if not isinstance(e, dict) or e["schema"] != 2 or e["timeframe"] != "15":
                raise ValueError("Extended schema 2 and M15 required")
            if fx and "strategy" in e or not fx and e.get("strategy") != "ORBITAL Crypto":
                raise ValueError("wrong product")
            if not isinstance(e["symbol"], str) or not e["symbol"]:
                raise ValueError("symbol required")
            symbol = symbol or e["symbol"]
            if symbol != e["symbol"] or (fx and symbol.split(":")[-1] != "EURUSD"):
                raise ValueError("expected one symbol and EURUSD for PARALLAX")
            kind, direction = e["event"].split("_")
            if direction not in ("LONG", "SHORT") or e["side"] != direction:
                raise ValueError("invalid side")
            if kind not in ("ENTRY", "ADD", "EXIT") or e["action"] != ("CLOSE" if kind == "EXIT" else "OPEN"):
                raise ValueError("invalid event or action")
            now, ref, units = e["bar_close_time"], e["trade_id"], e["units"]
            if any(type(n) is not int or n <= 0 for n in (now, ref, units)):
                raise ValueError("expected positive integer timestamps and units")
            if now < last or (now == last and (previous, kind) != ("EXIT", "ENTRY")):
                raise ValueError("order violation or duplicate")
            price = number(e["price"])
            if price <= 0:
                raise ValueError("positive price required")
            if kind == "ENTRY":
                if prices or units != 1 or ref != now - 900000:
                    raise ValueError("entry requires flat state and M15 opening time as ID")
                ticket, side = ref, direction
                prices = [price]
            else:
                if not prices or (ticket, side) != (ref, direction):
                    raise ValueError("unmatched ticket or direction")
                if kind == "ADD":
                    if units != len(prices) + 1 or units > (6 if fx else 2):
                        raise ValueError("invalid add size")
                    prices.append(price)
                else:
                    if units != len(prices) or e["reason"] not in ("SWEEP", "HTF", "STOP"):
                        raise ValueError("exit size or reason mismatch")
                    gross = sum((price - p) * (10000 if fx else 100 / p) for p in prices)
                    net = (gross if side == "LONG" else -gross) - cost * units
                    reported = number(e[metric])
                    closed.append({"trade_id": ticket, "side": side, "units": units,
                                   "reported": float(reported), "rebuilt": round(float(net), 6),
                                   "within_rounding": abs(net-reported) <= D("0.05" if fx else "0.005")})
                    prices = []
            last, previous = now, kind
        except (ValueError, KeyError, TypeError, InvalidOperation, ArithmeticError) as err:
            raise ValueError(f"line {line} invalid or inconsistent ({type(err).__name__})") from None
    if symbol is None:
        raise ValueError("empty stream")
    total = sum(D(str(c["rebuilt"])) for c in closed)
    count = sum(c["units"] for c in closed)
    return {"product": product, "symbol": symbol, "metric": metric,
            "closed": len(closed), "open_units_excluded": len(prices),
            "mismatches": sum(not c["within_rounding"] for c in closed),
            "net_sum": float(total), "extra_cost_per_unit": float(extra),
            "stressed_sum": float(total-extra*count), "cycles": closed}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("product", choices=["parallax", "orbital"])
    cli.add_argument("file", type=Path)
    cli.add_argument("--cost", required=True, type=D, help="round trip per unit in pips or percentage points")
    cli.add_argument("--extra", default=D(0), type=D, help="additional cost per closed unit")
    args = cli.parse_args()
    try:
        with args.file.open(encoding="utf-8-sig") as stream:
            report = audit(stream, args.product, number(args.cost), number(args.extra))
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    print(json.dumps(report, indent=2))
    raise SystemExit(1 if report["mismatches"] else 0)
