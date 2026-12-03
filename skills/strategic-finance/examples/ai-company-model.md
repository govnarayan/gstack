# Worked AI company model

Open [ai-company-model.xlsx](ai-company-model.xlsx) at Overview. Choose Base, Slow activation or Owned compute expansion. Trace a figure through the statements and schedules, then use Checks to reconcile the balance sheet and cash. All companies, contracts, values and decisions are synthetic.

## Model anatomy

| Schedule | What drives it |
|---|---|
| Revenue | Eligible opportunities, attach, deployment capacity, contractual renewals, platform invoices, accepted and billable workloads |
| AI serving | Paid workload versus total attempts, fallbacks, cached and uncached input, output tokens, tools, human review, owned capacity and API overflow |
| People and operating expense | Hiring by function, cash compensation, stock-based compensation, training and evaluation compute, contract commissions |
| Working capital | Annual invoicing, earned revenue, collections, cloud credits and expiry, vendor payments, commission assets |
| Assets and funding | Purchased vs commissioned equipment, depreciation, lease balances, debt draw and repayment, assumed equity funding |
| Statements and checks | Income statement, balance sheet, indirect cash flow and independent direct cash-flow proof across 24 months |

The application charges an annual platform fee plus separate consumption. A capped deployment team delays the start of both revenue streams. New commitments and billed usage enter A/R, then collect a month later. The platform fee is earned over the service term. An API credit top-up uses cash upfront. Consumption and expiry move the prepayment asset and cost. Training compute is a separate R&D expense.

## Decisions to reproduce

| Decision | Evidence in the model |
|---|---|
| Fund an owned serving investment? | Base and Owned compute use the same demand and commercial assumptions. Over the modeled horizon, owned compute reduces operating income by about $2.0m and cash after capex by about $3.7m. At full modeled capacity, about $102k of avoided monthly API expense is offset by about $38k of power. The remaining $64k does not cover $55k fixed cash cost and $75k depreciation. |
| What is the funding exposure under slow activation? | Slow activation keeps minimum cash above the $2.2m floor with the assumed raise. Strip out the raise and the funding gap to that floor is about $6.58m. Do not commit spend against an unapproved raise. |
| What if the parent books demand faster? | Increase eligible opportunities with deployment capacity fixed. Follow signed backlog, go-lives, invoices and collections. Billing starts at go-live, so selling above deployment capacity builds backlog without bringing in cash earlier. |

The case uses expected customer counts and simplified monthly lags. All terms are invented, including commission amortization, lease payments and financing. The model excludes actuals, purchase accounting, entity consolidation, tax schedules and intra-month liquidity. It includes company-wide statement totals for one synthetic enterprise AI application. The other AI archetypes in the skill describe how to adapt the build.

## Rebuild and verify

The [assumptions](../assets/ai-application-example/assumptions.json) supply the fixture. The committed workbook is the reference copy, and the tests check it directly. The [workbook generator](../scripts/build_ai_company_model.mjs) depends on `@oai/artifact-tool`, which is not published on npm, so most readers cannot rerun it. Where that package is available, run the generator with Node. Set `GSTACK_NODE_MODULES` to the runtime node_modules path when the package is installed outside the repository. The first command argument can override the workbook output path.

Run [the workbook check](../scripts/check_ai_company_model.py) on the exported file. To independently check each scenario export, set `GSTACK_EXPORT_SCENARIOS` to a scratch directory before running the generator. The same live inputs are editable in the workbook.
