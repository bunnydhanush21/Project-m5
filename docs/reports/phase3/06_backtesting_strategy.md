# Backtesting & Simulation Strategy

## Simulation Mode
By adding an `Account` via the UI and selecting the "Paper" or "Simulation" broker type, the backend instantiates a `PaperExchange` client.

## Prop Challenge Simulation
Users can assign a strict Prop Firm `RuleProfile` to a Paper account. The `RuleEngine` will enforce limits exactly like live trading. This allows traders to forward-test their AI agents and Telegram signals against a firm's specific passing criteria before purchasing the challenge.

## Data Replay
The engine can be configured to read from `signal_log` and historically replay signals through the rule engine to generate Pass/Fail analytics.
