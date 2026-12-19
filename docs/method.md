# From market context to a decision

[Overview](../README.md) · [Data guide](data.md)

A sweep means the price crosses a prior range extreme while a relative imbalance points the other way. The imbalance is derived from price series. It cannot identify who traded, which orders were resting there or how much cash moved.

```mermaid
flowchart TD
    A["Asset and comparison markets"] --> B["Relative imbalance"]
    B --> C{"Range extreme crossed with opposing imbalance?"}
    C -->|No| W["Wait"]
    C -->|Yes| D["Arm a time-limited setup"]
    D -->|Expired or invalidated| W
    D --> E{"Hourly context and fresh M15 confirmation"}
    E -->|Pending| D
    E -->|EUR/USD| P["PARALLAX reference cycle"]
    P --> L["Lens tracks Original and Session ATR"]
    P --> F{"Active model accepts?"}
    E -->|Crypto| O{"Basket ready, direction allowed and short trend check satisfied?"}
    F -->|Yes| T["Entry at confirmed close"]
    F -->|No| S["Skip active entry"]
    O -->|Yes| T
    O -->|No| W
    T --> U["Track exposure and close conditions"]
    U --> X["Exit before a same-bar reversal"]
```

This diagram condenses the decision sequence. A blocked ORBITAL entry still needs a fresh qualifying confirmation within a valid setup. Lens reads the reference cycle independently of the active PARALLAX model.

## PARALLAX · Edition 01 · v1.0.3

**EUR/USD on M15.** A synthetic dollar reference combines DXY with four currency pairs aligned to the dollar side. The engine considers relative momentum, its change, volatility and displacement from the daily open. A confirmed sweep can arm a setup. A close through its adverse extreme or a timeout invalidates it. The hourly state uses a completed H1 bar.

**Trade** follows one of 14 selectable models. Original admits each base entry. Session ATR applies a volatility ceiling during a configured session window. It classifies the bar by its opening clock time and confirms the decision at the close. A skipped reference position can remain in progress while the active model is flat.

**Lens** follows completed reference cycles in scope. For a retained cycle its contribution is zero. For a skipped one the contribution is the negative of its net result. A positive contribution measures an avoided loss and a negative one measures a missed gain. A zero value alone cannot identify a skipped break-even trade. Lens has separate informational SKIP conditions.

## ORBITAL Crypto · 1.1

**Standard M15 candles.** The reference uses USDT dominance and rotation between BTC and altcoins. The rotation direction depends on the asset. The basket adjusts for overlapping constituents. Input availability and a warm-up period matter. A carried-forward quote can still be stale.

A sweep can arm a long or short. The engine tracks intraday bias and closed hourly context. An old hourly confirmation can stop restricting direction. A fresh intraday trigger, an eligible direction and a ready basket are still required. Shorts also require the prior daily close below its daily EMA.

The first adverse touch decides whether the position may add one unit. An early touch or one outside the permitted window consumes the opportunity. The journal keeps the last twelve completed positions for inspection. A blocked setup never becomes a journal trade.

## Position accounting

Both scripts can exit on an opposing sweep on M15 or H1, or on an enabled close stop. A close stop is evaluated relative to the first entry. The two products use different stop units. Neither indicator places a protective broker order. An exit takes priority over an add and precedes a new entry at the same close.

## Comparison protocol

1. Freeze the version, instrument, feed, timeframe, session clock, model, costs and add rules. Record the warm-up interval and preserve a later period for evaluation.
2. Keep the candidate timestamps fixed when testing an entry veto. For PARALLAX use Lens on completed references. For ORBITAL capture all candidates before the daily filter in a separate private experiment. Extended trade alerts alone omit rejected candidates.
3. For a conventional benchmark, define a trend rule on the same closed candles in advance. Compare retained and skipped candidates under identical exits, sizes and costs. Run a separate chronological simulation if strategies can take different overlapping positions.
4. Report counts, avoided losses, missed gains, net difference by period and sensitivity to the largest contributors. Compare first units with the full positions. Disclose missing data and exclude incomplete outcomes consistently.
5. For execution research, obtain time-aligned bid and ask, latency and fee assumptions. The included fixed-cost arithmetic does not simulate fills. A return on capital requires sizing, collateral and a capital path.

No benchmark results are asserted here. The illustrations deliberately include favorable and unfavorable paths.
