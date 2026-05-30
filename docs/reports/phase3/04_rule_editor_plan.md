# Dashboard Rule Editor Integration Plan

## Goal
Build a React interface (`frontend/src/components/risk/RuleEditor.tsx`) to allow users to visually edit Account Profiles.

## Components
1. **Account Selector:** Dropdown to switch between "Personal Live", "Funded Challenge 1", etc.
2. **Rule Categories Tabs:**
   - Risk Limits (Max DD, Max Loss)
   - Trading Restrictions (Allowed pairs, holding times)
   - AI Controls (Minimum Confidence, required MLX validations)
3. **JSON Override:** An advanced mode text area for power users to paste raw JSON profile configs.

## Data Persistence
- Connect to `fastapi_server.py` via `POST /api/rules/profile`.
- The backend will write the updated JSON directly to the SQLite `rule_profiles` table and broadcast an event to `EventEngine` to hot-reload the rules.
