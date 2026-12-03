# Finance decision record

Use the relevant fields in the existing workbook, forecast or approval record. Keep the same assumption and decision IDs when crossing a system boundary.

| Record | Fields |
|---|---|
| Decision | ID, entity, decision, alternatives, scope, currency, evidence cutoff, decision date, sponsor, authority |
| Assumption | ID, description, value or range, unit, period, source and date, status, operating owner, scenario, switch point |
| Version | Scenario ID, original source/version, approval state, approved date, changed assumption IDs, editor, approver |
| Diligence to budget | Assumption ID, original and funded value, fiscal period, entity/cost center, model line, funding authority, owner, readiness evidence |
| Forecast exception | As-of date, comparison version, changed driver, scope, variance and cash effect, source, uncertainty, decision and deadline |
| Spending decision | Alternative, displaced work, incremental economics by period, dated cash trough, cash floor, proposed spend, release and stop conditions |
| Handoff | Decision ID, receiving record, owner, accepting evidence, effective period and latest useful date |

## Acceptance

Cross-check opening and closing balances and ensure all bridge contributions sum. Inspect actual scope and dates. Recompute one material outcome from the original source inputs. Document what would flip the choice. Capture the receiving owner's acceptance or the precise remaining question.
