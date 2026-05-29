# Data Model Design (SQLite)

To support the Multi-Account ecosystem, the following schema is implemented.

## 1. `accounts` Table
Stores trading account credentials and status.
- `id` (PK, UUID)
- `name` (e.g., "Personal Live", "FundingPips 100k")
- `broker_type` (Enum: "CTRADER", "PAPER")
- `credentials` (JSON encrypted: ClientID, Secret, Token)
- `rule_profile_id` (FK to `rule_profiles`)
- `is_active` (Boolean)

## 2. `rule_profiles` Table
Stores the reusable templates.
- `id` (PK, UUID)
- `name` (e.g., "Strict Prop Rules")
- `description`
- `rules_json` (JSON blob containing all risk, trading, and AI thresholds)

## 3. `rule_violations` Table
Audit log for rejected trades and compliance monitoring.
- `id` (PK)
- `account_id` (FK)
- `timestamp`
- `signal_data` (JSON)
- `violated_rule` (e.g., "DAILY_LOSS_LIMIT")
- `reason` (Text)

## 4. `daily_equity_snapshots` Table
Required for accurate High-Water Mark and trailing drawdown calculations.
- `account_id` (FK)
- `date`
- `start_balance`
- `start_equity`
- `high_water_mark`
