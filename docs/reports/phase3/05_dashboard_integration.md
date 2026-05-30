# Compliance Monitoring Dashboard Plan

## UI Enhancements
1. **Multi-Account Aggregation:** The top-level metrics grid will now support switching the view context between accounts (or a total aggregate view).
2. **Compliance Status Panel:** A new widget `frontend/src/components/dashboard/ComplianceStatus.tsx` will display:
   - Current Drawdown vs Max Drawdown Limit
   - Daily Loss vs Daily Loss Limit
   - Rule Violation Count (fetched from `rule_violations` table).

## Backend Enhancements
Add a new endpoint `GET /api/accounts/compliance` to aggregate these rule engine checks.
