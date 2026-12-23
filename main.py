#!/usr/bin/env python3
"""Deterministic cross-sectional paper trader for bars-replay/v1."""
import json
import sys

WINDOW = 12
MAX_WEIGHT_BPS = 2600
MIN_TRADE = 1


class Trader:
    def __init__(self, hello):
        self.symbols = [x["symbol"] for x in hello.get("symbols", [])]
        fees = hello.get("fees", 0) or 0
        if isinstance(fees, dict):
            self.fee_bps = int(fees.get("fee_bps", 0) or 0)
            self.slippage_bps = int(fees.get("slippage_bps", 0) or 0)
            self.min_notional = int(fees.get("min_notional_quote_units", 0) or 0)
        else:
            self.fee_bps = int(fees)
            self.slippage_bps = 0
            self.min_notional = 0
        caps = hello.get("caps", {}) or {}
        if not isinstance(caps, dict):
            caps = {}
        self.max_weight_bps = min(MAX_WEIGHT_BPS, int(caps.get("max_weight_bps", MAX_WEIGHT_BPS)))
        self.max_orders = max(1, int(caps.get("max_orders_per_bar", 16)))
        self.history = {s: [] for s in self.symbols}
        self.last_price = {}
        self.cooldown = {s: 0 for s in self.symbols}
        self.known_qty = {s: 0 for s in self.symbols}
        self.trade_count = 0

    @staticmethod
    def _price(bar):
        return int(bar.get("c", bar.get("close", 0))) / 1000000.0

    def _signal(self, symbol):
        h = self.history[symbol]
        if len(h) < 4:
            return 0.0, 1.0
        short = h[-1] / max(h[-4], 1e-12) - 1.0
        long = h[-1] / max(h[0], 1e-12) - 1.0
        returns = [(h[i] / max(h[i - 1], 1e-12)) - 1.0
                   for i in range(max(1, len(h) - 6), len(h))]
        vol = sum(abs(x) for x in returns) / max(len(returns), 1)
        return 0.65 * short + 0.35 * long, max(vol, 0.0025)

    def _positions(self, account):
        result = {}
        for p in account.get("positions", []):
            result[p["symbol"]] = int(p.get("qty", 0))
        return result

    def batch(self, msg):
        seq = msg.get("seq")
        bars = msg.get("bars", [])
        for bar in bars:
            symbol = bar.get("symbol")
            if symbol not in self.history:
                continue
            price = self._price(bar)
            if price > 0:
                self.history[symbol].append(price)
                self.history[symbol] = self.history[symbol][-WINDOW:]
                self.last_price[symbol] = price
                self.cooldown[symbol] = max(0, self.cooldown[symbol] - 1)

        account = msg.get("account", {})
        positions = self._positions(account)
        equity = max(int(account.get("equity_quote_units", 0)), 0)
        cash = max(int(account.get("cash_quote_units", 0)), 0)
        signals = [(s, *self._signal(s)) for s in self.symbols
                   if s in self.last_price and len(self.history[s]) >= 4]
        positive = [x for x in signals if x[1] > 0]
        # Breadth filter: stay in cash if fewer than half of observed assets rise.
        breadth_ok = len(positive) * 2 >= max(len(signals), 1)
        ranked = sorted(positive, key=lambda x: (x[1] / x[2], x[0]), reverse=True)
        targets = {s: 0 for s in self.symbols}
        if breadth_ok:
            for symbol, signal, vol in ranked[:2]:
                targets[symbol] = self.max_weight_bps

        orders = []
        fee_bps = self.fee_bps + self.slippage_bps
        for symbol in self.symbols:
            price = self.last_price.get(symbol, 0)
            if not price:
                continue
            current = positions.get(symbol, 0)
            current_value = current * int(round(price * 1000000)) // 1000000
            desired_value = equity * targets[symbol] // 10000
            # Keep a deterministic fee reserve on every proposed buy.
            fee_reserve = desired_value * max(fee_bps, 0) // 10000
            # Sell stale/overweight holdings, with a simple trailing loss exit.
            peak = max(self.history[symbol]) if self.history[symbol] else price
            trailing_exit = price < peak * 0.93
            if current > 0 and (targets[symbol] == 0 or trailing_exit):
                orders.append({"symbol": symbol, "side": "sell",
                               "qty": str(current),
                               "max_slippage_bps": 100,
                               "client_id": "%s-exit-%s" % (seq, symbol)})
                self.trade_count += 1
                self.cooldown[symbol] = 2
                continue
            delta = desired_value - current_value
            if delta < 0 and current > 0 and -delta > self.min_notional:
                excess_qty = min(current, int((-delta) / max(price, 1e-12)))
                if excess_qty > 0:
                    orders.append({"symbol": symbol, "side": "sell",
                                   "qty": str(excess_qty),
                                   "max_slippage_bps": 100,
                                   "client_id": "%s-trim-%s" % (seq, symbol)})
                    self.trade_count += 1
                    if len(orders) >= self.max_orders:
                        break
                    continue
            if (delta > 0 and self.cooldown[symbol] == 0 and
                    cash > delta + fee_reserve and delta >= self.min_notional):
                notional = min(delta, cash - fee_reserve)
                orders.append({"symbol": symbol, "side": "buy",
                               "notional_quote_units": str(max(MIN_TRADE, notional)),
                               "max_slippage_bps": 100,
                               "client_id": "%s-enter-%s" % (seq, symbol)})
                self.trade_count += 1
            if len(orders) >= self.max_orders:
                break
        return {"type": "reply", "seq": seq, "orders": orders[:self.max_orders]}


def main():
    trader = None
    for raw in sys.stdin:
        if not raw.strip():
            continue
        message = json.loads(raw)
        if message.get("type") == "hello":
            trader = Trader(message)
            continue
        if message.get("type") == "done":
            return 0
        if message.get("type") == "batch" and trader is not None:
            sys.stdout.write(json.dumps(trader.batch(message), separators=(",", ":")) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
