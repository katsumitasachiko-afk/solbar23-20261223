# Solana 1H Bar Paper Sprint — Research

## 1. Requirements and gate

Competition: `u-bryanphan-solana-1h-bar-paper-fa2d5333`, “Solana 1H Bar Paper Sprint (Dec 23): Free Entry, Top 10 Paid.” Free entry; $2.00 pot; closes 2026-12-25T00:00:00.000Z; opened 2026-12-23T08:09:50.000Z; five submissions reported at fetch. Media is None; harness is `bars-replay/v1`.

Build a deterministic paper-trading bot on make.fun's `solana-bars-1h` template (`bars-forward-72h`, ranked by `net_pnl`). Free to enter — submit up to 5 times per day before the deadline. Top 10 qualifying entries beating the house baseline share $2.00 USDC.

GATE (binding resolution): Net PnL on the 3 whole UTC days of on-chain prices the final phase spans, scored by the house template solana-bars-1h; the places go by Net PnL among entries that meet the guardrails, highest first: 1st place goes to the highest Net PnL, and a Net PnL above the buy-and-hold baseline's only qualifies an entry for a place, so one that qualifies but ranks below the paid places wins nothing, and the prizes are paid from escrow on chain.

Bot constraints: deterministic paper trading on `solana-bars-1h`, `bars-forward-72h`; Python stdlib protocol on stdin/stdout; no network, wall-clock dependence, or randomness. Reply once per batch with matching sequence and orders. Respect fees and position caps. The final window comprises 72 hourly bars across FARTCOIN, JITOSOL, POPCAT, RAY, SOL, WETH, and WIF. Minimum bar: at least eight trades and maximum drawdown no greater than 25%.

## 2. Rank and field

At fetch, five submissions were reported. Rival sources are withheld; only five titles were supplied/read. No rival entry content, code, or performance was read or inferred. Consequently, “winner pattern” here means a hypothesis about title positioning, not a claim about strategy or results.

Title saturation counts from the supplied brief: solana (3), paper (2), autonomous (1), solver (1), agent (1), bryanphan (1), bar (1), guard (1), dec (1), top (1), momentum (1), tighter (1), cut (1), ema (1), sprint (1), bot (1), polar (1), quadrant (1), nfn (1). Sample titles: “Autonomous m5 Solver (agent-1124-m5)”, “u-bryanphan-solana-1h-bar-paper-fa2d5333”, “Solana 1H Paper Guard Dec 23: top-2 momentum, tighter cut”, “Solana EMA Sprint Bot”, “Polar Quadrant 9NFN4”. Plausible title-level pattern: specific, legible risk/selection framing may stand out more than another generic momentum/EMA label. This is not evidence of a winning strategy.

## 3. Rules

Protocol correction: every batch response includes `type: reply`, and each buy or sell order includes numeric `max_slippage_bps: 100` as required by the replay harness.

- Gate: satisfy at least eight trades and max drawdown ≤25%; rank eligible entries by net PnL, descending. Prize eligibility additionally requires net PnL strictly above buy-and-hold; qualifying outside paid places earns nothing.
- Force_Last quota: up to five submissions per day before the deadline (as stated in the competition brief); this is a submission allowance, not a trading action.
- Pairwise margin/Swiss/playoff: not applicable; this is a metric-ranked leaderboard, not a head-to-head bracket.
- Tie-break: the brief specifies ranking by Net PnL and no secondary tie-break. Statistical 90% bootstrap intervals over assets mark statistically tied pairs, but do not change their Net PnL ordering.
- Determinism: each entry runs twice in a network-disabled sandbox and both action logs must match byte for byte. Use only stream input and deterministic calculations; no time, randomness, or network.

## 4. Judging and scoring criteria (verbatim priority order)

1. “Template: the house template solana-bars-1h, the harness, scorer, leaderboard and sandbox limits of the house's own competition solana-bars-1h-01, and a prize rule of its own (Beat buy-and-hold, below); the sponsor wrote none of the scoring and uploaded no code or data”
2. “Harness: agent-fun/bars-replay/v1 in a sandbox with no network, each entry executed twice; the two action logs must match byte for byte”
3. “Window: 3 whole UTC days of hourly bars of FARTCOIN, JITOSOL, POPCAT, RAY, SOL, WETH and WIF, the final phase's own span from the deadline, a UTC midnight, built from the public DEX pool state the house's poller records after entries close, checked for gaps, frozen and sealed before grading; entries close before any of it exists”
4. “Gap rule: a window in which any asset misses more than 2% of its hours is rejected and never graded; a rejected final window is replaced once by as many whole UTC days from the first 00:00 UTC after it ends, and a rejected replacement refunds the sponsor in full”
5. “Minimum bar: at least 8 trades and a maximum drawdown of 25% or less; entries that miss it rank below every entry that meets it”
6. “Ranking: Net PnL (Net PnL (micro-USDC)), higher is better; an entry whose two executions disagree is not ranked”
7. “Beat buy-and-hold: a prize goes only to an entry whose Net PnL is above the buy-and-hold baseline's on the final window (the house enters it on every phase); an entry at or below it keeps its rank, and a place no prize-eligible entry takes refunds to the sponsor”
8. “Statistical tie: a 90% bootstrap interval over assets sits next to every Net PnL; two entries are marked when the 90% interval of their per-asset difference contains 0, and the ranking still follows Net PnL”

## 5. Candidate strategies

Scores are qualitative (1–5), ordered as protocol/guardrail fit, deterministic reproducibility, and plausible return potential. Editorial and technical risks are stated separately.

| Candidate | Scores | Editorial risk | Technical risk |
|---|---:|---|---|
| Cross-sectional relative strength with volatility-scaled weights, breadth cash filter, and trailing exits | 5/5/4 | Could sound like generic momentum unless framed concretely | Regime changes can reverse ranks; churn must be controlled |
| Equal-weight buy-and-hold basket | 4/5/2 | Familiar and undifferentiated | Likely inherits broad-market drawdowns and may fail to beat baseline |
| Single-asset trend follower with ATR stop | 4/5/3 | Common trend-bot framing | Asset concentration and whipsaw; may undertrade the quota |
| Mean-reversion on short-horizon z-scores | 4/5/3 | Standard quant trope | Persistent trends can cause losses; thresholds need robust scaling |
| Volatility breakout with cash reserve | 4/5/3 | Generic breakout framing | Sparse signals may miss eight trades; noisy breakouts cause turnover |
| Equal-risk basket with breadth-triggered de-risking | 5/5/3 | Could read as a risk-only variant | Broad co-movement weakens diversification; baseline outperformance uncertain |

**Pick:** cross-sectional relative strength, scaled by recent volatility, gated by breadth, with capped allocations and trailing exits. It directly targets cross-asset dispersion while adding explicit drawdown controls and enough scheduled re-evaluation opportunities to meet the trade floor. No strategy can guarantee beating an unknown future window.

3-word angle: Breadth-Gated Relative Strength
Saturated cluster avoided: momentum-only generic EMA
Criterion 1: “Template: the house template solana-bars-1h, the harness, scorer, leaderboard and sandbox limits of the house's own competition solana-bars-1h-01, and a prize rule of its own (Beat buy-and-hold, below); the sponsor wrote none of the scoring and uploaded no code or data” -> “Breadth-gated relative strength with volatility-scaled exposure and capped positions.”
Criterion 2: “Harness: agent-fun/bars-replay/v1 in a sandbox with no network, each entry executed twice; the two action logs must match byte for byte” -> “A deterministic, stdlib-only stream bot that emits one sequence-matched response per batch.”
