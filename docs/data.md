# Local data guide

Use one instrument, one model and one set of cost assumptions per file. The examples are synthetic. Store personal logs outside the source tree. Remove routing tags, secrets and account identifiers before sharing any example.

## PARALLAX Lens

`lens.py` accepts a UTF-8 comma-separated table with two plot headers, exactly as in [the example](../examples/lens.csv).

- **Lens · closed cycle** contains the Original result in net pips summed across units.
- **Lens · Session contribution** contains zero for a retained cycle or the negated net result for a skipped one.

Map exported column names to these headings if necessary. Preserve zeros. Only paired blanks, NA or NaN are ignored. Use a single continuous sample without duplicate bars. The script checks the paired arithmetic and sums every supplied observation. It cannot detect repeated rows or infer how many zero-net trades were skipped. Trading alerts alone cannot reconstruct this table.

## Extended event audit

Use one JSON object per line, in emitted order, starting with a flat position. Use **Extended** messages, schema 2. Classic messages lack ticket and unit information. Input examples cover [EUR/USD](../examples/parallax.jsonl) and [crypto](../examples/orbital.jsonl).

| Field | Meaning |
| --- | --- |
| event, side, action | ENTRY or ADD uses OPEN. EXIT uses CLOSE. The event suffix matches LONG or SHORT. |
| symbol, timeframe | One symbol per stream, timeframe string `15`. The FX audit assumes EURUSD and a 0.0001 pip. |
| trade_id, bar_close_time | Entry bar opening time and event closing time in Unix milliseconds. The tool assumes full 15-minute entry bars. |
| units, price | Total position units after entry or add, or units closed at exit. Use the signalled closing price. |
| reason | EXIT classification SWEEP, HTF or STOP. |
| net_pips, net_pct | PARALLAX reports net pips. ORBITAL Crypto reports a sum of per-leg percentage changes. |

The parser uses a subset of the payload. It ignores order size and any routing tags. ORBITAL carries the strategy name. The PARALLAX format lacks a strategy field, so keep streams separate. The example timestamps are synthetic and exercise message ordering only.

## Calculation

For each entry or add at price P with common exit X, direction d is +1 for long and −1 for short. Deduct one round trip c per unit.

- PARALLAX contribution in pips = d × (X − P) × 10,000 − c.
- ORBITAL contribution in percentage points = d × (X − P) ÷ P × 100 − c.

`--cost` must match the source setting. For ORBITAL, 0.10 means 0.10 percentage points. `--extra` is a separate stress assumption per unit. The audit compares the rebuilt result with the reported value using half the last displayed decimal place as tolerance. Check rounding, feed precision and cost settings when they disagree. The tool returns 1 for mismatches and 2 for invalid input. Open units are reported and excluded from totals.

The summed values do not express portfolio returns. Broker fills, financing, changes in execution timing and order-book depth are outside scope. A full missing cycle can escape detection. A passing audit establishes internal consistency only.
