# Operating financial models

Start with the purpose, entity, currency, horizon, evidence cutoff and decision owner. Read the [existing model method](../../financial-resource-decisions/references/models-and-financial-analysis.md) for schedule construction, definitions and controls. Reuse the current workbook unless its architecture makes a material error untraceable or an alternative impossible to test.

## Model the constraint where it occurs

Begin with the customer and the actual billing event. For subscriptions, maintain customer or contract cohorts with starts, renewals, churn, expansion and service periods. For consumption, use accepted deployments, cohort ramp, workload eligible for billing and the realized rate or contractual floor. For hybrids, establish whether the minimum buys a block of usage or is separate consideration. Check entitlements and revenue treatment with the respective owners.

Carry bookings, approved backlog, live deployment, usage, invoices, recognized revenue and receipts as different schedules where material. Keep one identity across the funnel. Reconcile accepted orders, deployments and backlog, including cancellations. Compare expected deployment and productive staffing against people and quotas available in the same window. A quarterly capacity total can fit and still miss a customer deadline.

Drive payroll from approved roles, starts, ramp and loaded compensation. Track capacity spend as minimums, fixed commitments and marginal consumption on the applicable terms. Attach prepay, cancellation and expiration dates. Model collections and disbursements separately from accounting revenue and expense. Cover cash, receivables, payables and capex where they change the decision. Use the controller's definitions if the assignment requires reported gross margin or a three-statement model.

## Choose what to build

| Condition | Choice and switch point |
|---|---|
| Decision turns on the next cash trough | Build dated cash and obligations first. Move from months to weeks when a receipt or payment could cross the approved cash floor within a month. |
| Sales can produce more signed work than teams can implement | Make backlog and reserved delivery capacity explicit. Lowering attach assumptions hides the owner of a delivery constraint. |
| Customers ramp differently | Split cohorts when a common ramp changes the choice or hides a large concentration. Preserve current mix in any backtest. |
| Multi-product or portfolio view | Keep entity schedules separate, then map common scope, periods, currency and definitions. Document transfer/elimination rules with Accounting. |
| Very early product | Model milestone and experiment spend against cash and evidence. Add funnel precision once observable conversion can test it. |

Snowflake's [annual report](https://www.sec.gov/Archives/edgar/data/1640147/000164014726000023/snowflake2026ars.pdf) is evidence that migration and consumption can matter after contract signature. It is a mature public infrastructure company. Transfer the signed-to-used distinction to a smaller AI business only when its contract and activation evidence support it. A ramp or funding threshold from Snowflake is unneeded. GitLab's [FP&A role description](https://handbook.gitlab.com/job-description-library/finance/finance/finance-planning-and-analysis/) is useful when Finance owns the operating plan and needs inputs from staffed teams. A founder-led company may assign both roles to one person.

1. Record the source, date, event and owner so model and actuals use the same definition. [ICAEW spreadsheet principles](https://www.icaew.com/technical/technology/excel-community/20-principles-for-good-spreadsheet-practice-2024-edition)
2. Track signed-to-live cohorts and pin actual staffing and cash obligations to periods so demand arrives when service and liquidity can support it. [Worked decisions](../examples/worked-decisions.md)
3. Reconcile volume and cash roll-forwards, recompute one material number independently and test a bad input before releasing the model. [GAO cost guide](https://www.gao.gov/assets/gao-20-195g.pdf)
