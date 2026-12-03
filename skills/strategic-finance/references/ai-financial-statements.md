# AI company financial statements

Use this module when pricing, delivery and cost depend on AI workload. Establish the saleable unit, acceptance condition, billed unit and cash terms before designing the schedules. Start with the company's chart of accounts, contracts, telemetry and accounting policies. Map each major cost to the team, service purpose and treatment that Finance can verify.

## Choose the financial model by business mechanism

| Business | Income statement drivers | Balance sheet and cash questions |
|---|---|---|
| Enterprise AI application | Platform subscriptions, billable work, deployment-limited activation, inference, retrieval, human remediation, production support and R&D compute | Annual billing versus earned revenue, usage receivables, customer advances, prepaid API credits, incremental commissions, payroll and vendor payment lags |
| Model or API provider | Billable cached and uncached tokens, output and reasoning, batch versus interactive mix, capacity utilization, training and evaluation cost | Cloud commitments, prepayments, receivables, capacity scarcity, owned infrastructure or leases and funding |
| GPU infrastructure provider | Reserved capacity available for service, deployment dates, power, network, operations and depreciation | Equipment and construction in progress, supplier deposits, secured debt, lease assets and liabilities, customer prepayments and debt service |

Treat a hybrid as separate schedules with agreed allocation rules. Maintain the purpose of each workload before combining spend. Revenue billed per accepted resolution can coexist with cost incurred on submission, retries, unsuccessful work and escalation. Put production in the production cost build and experiments in the R&D build. Keep source tags for mixed use and reconcile unassigned usage before relying on product margin.

## Decisions that change with better evidence

### API reprice

Replay the same workload and service window with eligible cached input, output, tools, fallbacks and human review. A lower token bill can be offset by more exceptions. Report cost per accepted result and isolate expensive cohorts.

When remaining committed spend is nonrefundable, split the volume curve where incumbent usage drops below the minimum. Include fixed parallel costs only when the alternative runs. Compare staying put, the eligible cap and volumes on both sides of that point. Report the profitable interval and cap migration at verified quality and capacity. The [routing replay](../scripts/commitment_routing.py) uses a [synthetic minimum-spend example](../assets/ai-application-example/commitment-routing-case.json).

### Owned GPU payback

Solve for eligible routed volume with overflow, peak headroom and idle time. Compare the switch with commissioned capacity. Show fixed cash cost, depreciation, upfront cash, financing and credit expiry.

### Liquidity from billing

Bridge annual platform bills into receivables, collections and deferred revenue. Verify the bill trigger. Billing or a potential raise can change apparent liquidity without improving recurring unit economics.

### Prepayment expiring before use

Reconcile eligible spend, credits applied, cash paid and expiry. Test moving work off the provider after purchase. A lower quoted rate can coexist with more cash at risk.

### Acquired company scaling

Keep standalone economics, incremental parent-sourced business and displaced activity separate. Tie an earlier benefit to confirmed sellers, paid incentives, staffed go-live slots and the first paying cohort.

Use the [sources and transfer notes](ai-finance-source-notes.md) to check the analogy. The [worked AI application model](../examples/ai-company-model.md) covers the application archetype and a matched serving investment. Read [acquisition planning](acquisition-and-strategic-investment-finance.md) for the ownership and approval boundary.

## Finance handoff

Provide the source-to-line map, assumptions, financial statements, smallest decision-grade set of scenarios, unresolved issues and next decision date. On live work get the model owner to confirm material accounting classifications, impairment, capitalization, lease terms and actual funding. A synthetic schedule is useful for the economic question and illustrative for financial reporting.
