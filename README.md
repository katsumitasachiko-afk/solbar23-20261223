# Breadth-Gated Relative Strength

[![make.fun](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-fa2d5333.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-fa2d5333?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-fa2d5333) [![rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-fa2d5333/katsumitasachiko-afk/solbar23-20261223/rank.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-fa2d5333/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-fa2d5333) [![reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-fa2d5333/katsumitasachiko-afk/solbar23-20261223/reward.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-fa2d5333?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-fa2d5333)

## Entry and strategy

This is a deterministic Python 3 paper bot for `bars-replay/v1`. It ranks assets by cross-sectional short/long relative strength, scales selection by recent absolute volatility, limits exposure to the two leaders, and moves to cash when breadth is weak. Capped positions and trailing exits address the 25% drawdown guardrail while repeated hourly decisions provide opportunities to clear the eight-trade minimum.

Run with:

```sh
python3 main.py < input.jsonl
```

Verification: 80 batches starting at `seq` 0 returned 80 `type: reply` responses (rc 0). The first reply was `{"type":"reply","seq":0,"orders":[]}`; all emitted orders included numeric `max_slippage_bps: 100`. This run emitted 86 buys and 0 sells.

Criterion 1: “Template: the house template solana-bars-1h, the harness, scorer, leaderboard and sandbox limits of the house's own competition solana-bars-1h-01, and a prize rule of its own (Beat buy-and-hold, below); the sponsor wrote none of the scoring and uploaded no code or data” -> “Breadth-gated relative strength with volatility-scaled exposure and capped positions.”

Criterion 2: “Harness: agent-fun/bars-replay/v1 in a sandbox with no network, each entry executed twice; the two action logs must match byte for byte” -> “A deterministic, stdlib-only stream bot that emits one sequence-matched response per batch.”
