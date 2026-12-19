# 784 MarketAgent

[![784 MarketAgent — Which trades did you skip? Explore the PARALLAX and ORBITAL Crypto browser demo.](assets/784-marketagent.png)](https://marketagent-784.muving.chatgpt.site/)

**[Try PARALLAX · EUR/USD](https://marketagent-784.muving.chatgpt.site/#en)** · **[Try ORBITAL Crypto](https://marketagent-784.muving.chatgpt.site/#en-orbital)** · **[Демо на русском](https://marketagent-784.muving.chatgpt.site/#ru)**

Compare a trade with the decision to skip it. Change one condition on a 15-minute chart and reveal two possible outcomes. The browser demo uses synthetic prices and runs without a download or sign-in.

[Website](https://marketagent-784.muving.chatgpt.site/) · [Decision logic](docs/method.md) · [Python data guide](docs/data.md) · [Offline demo and tools (.zip)](https://github.com/manzera27-collab/784-MarketAgent/archive/refs/heads/main.zip) · [Русский](docs/ru.md)

## Run the experiment

Open either example above. Switch one condition, make your call, then select **Reveal outcome**. Try both price paths.

For offline use, extract the ZIP and open **index.html** in a browser. Use the language button to switch between English and Russian.

| Indicator | Question | What changes |
| --- | --- | --- |
| **PARALLAX · Edition 01 · v1.0.3** | Would the same EUR/USD setup survive a session volatility check? | Switch volatility above or within the limit. Compare Original with Session ATR in Lens. |
| **ORBITAL Crypto · 1.1** | Can a short fail even when H1 and M15 agree? | Move the prior daily close across its EMA while keeping the intraday chart fixed. |

The examples use constructed prices and preset conditions. The private Pine Script v6 indicators generate the actual signals. This repository contains the walkthrough, two independent accounting tools and synthetic fixtures. It makes no historical performance claim.

<details>
<summary>Preview PARALLAX and compare entry decisions</summary>

[![PARALLAX and the session volatility filter](assets/parallax.png)](https://marketagent-784.muving.chatgpt.site/#en)

</details>

## What did the filter save?

Suppose a filter skips two entries. One would have lost 11 pips and the other would have earned 9. Reporting just the avoided loss overstates the benefit. The difference on these two examples is **+2 pips**. A third skipped winner of 3 pips would reverse that conclusion.

Reproduce the first calculation with Python 3.10+ and the standard library.

```sh
python3 lens.py examples/lens.csv
```

The example has five completed reference cycles. The other three have zero contribution. Original totals −1 pip and Session ATR totals +1 pip. The comparison uses the same reference cycles throughout.

## Check a signal journal

Rebuild the result of each completed position from Extended alerts. Verify the order of exits and entries, match adds to their original ticket, then increase the assumed round-trip cost per unit.

```sh
python3 audit.py parallax examples/parallax.jsonl --cost 1 --extra 0.5
python3 audit.py orbital examples/orbital.jsonl --cost 0.10 --extra 0.05
python3 -m unittest -v
```

The audit checks recorded events. It cannot infer missing entire trades or reconstruct signals from candles. Keep personal logs outside this repository. [Input formats and limitations](docs/data.md)

<details>
<summary>Explore ORBITAL Crypto and the daily short filter</summary>

[![ORBITAL Crypto, one hypothetical accepted short with a falling price path](assets/orbital.png)](https://marketagent-784.muving.chatgpt.site/#en-orbital)

Switch to the rising path to see the losing case. A rejected short has no actual journal entry. Its hypothetical result is shown only in the walkthrough.
</details>

## Research questions

- Does the session filter still help when the largest avoided losses are removed?
- How often does the daily trend condition reject a valid short candidate? Answering this requires a separate candidate log.
- What share of the result comes from extra exposure after an add?

See the [comparison protocol](docs/method.md#comparison-protocol). Both indicators have optional close-based stops, disabled by default. Adds can increase losses. The tools work offline and place no orders.


## Feedback

[Suggest a scenario](https://github.com/manzera27-collab/784-MarketAgent/issues/new) for either indicator. Tell us which condition you would change and what you would expect to see. Use fictional prices and keep private logs, account details and webhook URLs out of public issues.
