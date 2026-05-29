# Multi-Account Rule Engine Architecture

## 1. System Overview
The Multi-Account Rule Engine transforms AI Bravo into a multi-portfolio manager. Instead of a single, hardcoded risk manager, the system uses a dynamic `RuleEngine` that evaluates signals against customizable `RuleProfiles` attached to individual `Accounts`.

## 2. Core Components

### 2.1 AccountManager
- **Responsibility:** Maintains a registry of active trading accounts (both Live cTrader accounts and Paper/Demo accounts).
- **Function:** Instantiates connection clients (`CTraderExchange`) per account and syncs their real-time state (balance, equity, open positions).

### 2.2 RuleProfile
- **Responsibility:** A collection of JSON-defined rules categorized into Risk, Trading, Funded, and AI parameters.
- **Inheritance:** Profiles can inherit from base templates (e.g., "Base FTMO Profile" -> "My Aggressive FTMO Challenge").

### 2.3 RuleEngine (The Interceptor)
- **Responsibility:** Acts as middleware between Signal Generation and Execution.
- **Flow:**
  1. Telegram/AI generates `SignalEvent`.
  2. `RuleEngine` iterates over all target `Accounts`.
  3. For each account, it evaluates the `SignalEvent` against the account's `RuleProfile`.
  4. If passed, it delegates to the Account's `PositionSizer` and then executes.
  5. If failed, it logs a `RuleViolation` and drops the signal for that specific account.

## 3. Data Flow
`Signal -> PreTradeValidator (AI Check) -> AccountManager Broadcast -> RuleEngine (Per Account) -> cTrader API`
