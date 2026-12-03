---
name: strategic-finance
description: Own an operating financial model or recommend a finance decision on growth, pricing, budgets, forecasts, capital allocation, acquisitions or strategic investments. Use for deal diligence, sign-to-close planning, Day 1 readiness, post-close funding and value realization, or when translating operating drivers into financial outcomes and allocating funding. For delegated affordability analysis by a Strategy & Operations, BizOps or Chief of Staff operator, use financial-resource-decisions instead.
metadata:
  capabilities: [finance-operating-models, finance-capital-allocation, finance-business-economics, finance-forecast-ownership, acquisition-operating-finance]
  context:
    required:
      - market.jurisdiction=US
      - org.scope
      - role.authority
      - work.domain=finance|resource_allocation|business_model|planning|decision_support
    adapts_by:
      - role.mandate
      - org.stage
      - org.size_band
      - org.public_status
      - company.archetype
      - company.product_maturity
      - company.go_to_market_motion
      - operating.maturity
      - governance.regime
      - data.sensitivity
      - task.consequence
    excluded_when:
      - market.jurisdiction!=US
---

# Strategic finance

Own the financial view of how the business operates and use it to make a decision. An operating financial model links business activity, resources and commitments to revenue, costs and cash. The budget commits resources. The forecast updates the expected outcome. The existing business review uses the financial exception to make or escalate a decision.

Use this skill for ownership of the model or a finance recommendation with a named sponsor. For delegated affordability analysis, use the financial resource decisions skill. Establish who owns the forecast, certifies actuals, approves funds and supplies operating evidence. Accounting policy, transaction terms, treasury execution and external reporting go to their functional owners.

## Run the work

1. Read the company record, actuals and commitments. Check material public evidence. State the requester, authority, cutoff and unresolved fact most likely to change the decision.
2. Scope the model. Reconcile existing versions and mark inputs as observed, reported, inferred or proposed.
3. Record each driver's source, period, owner and range. Confirm delivery, spending and collections can support the switch point by the deadline.
4. Show the choice, strongest objection, feasible alternative and financial effect. Recompute the decisive number and route the evidence to the owner.

## Modules

| Decision | Read |
|---|---|
| Build or repair a driver-based financial model | [Operating financial models](references/operating-financial-models.md) |
| Model an AI application, API provider or GPU infrastructure company | [AI financial statements](references/ai-financial-statements.md) |
| Choose which investments to fund and when | [Long-range planning and investment decisions](references/long-range-planning-and-capital-allocation.md) |
| Decide pricing, packaging, serving economics or commitment size | [Business economics and monetization](references/business-economics-and-monetization.md) |
| Turn an approved plan into a budget, update the forecast or explain a financial miss | [Budget, forecast and performance](references/budget-forecast-and-performance.md) |
| Release spending against a thin cash cushion or restricted balance | [Dated liquidity and spend release](references/dated-liquidity.md) |
| Reprice a deal, fund integration or reforecast acquired revenue, spend and cash | [Acquisition and strategic investment finance](references/acquisition-and-strategic-investment-finance.md) and [acquisition operating decisions by phase](references/acquisition-operating-decisions.md) |

Start with the [worked AI company model](examples/ai-company-model.md) when building statements and testing capacity or liquidity. Use the [decision record](templates/finance-decision-record.md) as a field map for existing workbooks and approvals.

For an acquisition question, start with the financial decision due next. For each operating fact that affects it, name the financial record and line, previous and revised driver, affected periods, P&L and cash impact, and Finance's recommendation. If inputs are missing, give the calculation, required evidence, and interim forecast treatment. Show changes from the approved deal case or funded budget without overwriting either. Record the handoff in the [acquisition finance bridge](templates/acquisition-finance-bridge.md) and follow the [worked acquisition lifecycle](examples/acquisition-lifecycle.md). Replay the [smaller operating decisions](examples/worked-decisions.md) when you need to isolate bookings, deployment and cash timing.

## Decision checklist

Use the [shared baseline](../../GSTACK-CORE.md#before-giving-advice) to establish who is asking and which facts could change the answer.

1. Tie each material driver to its source, unit and period so a change can be traced to the right assumption. [GAO cost guide](https://www.gao.gov/assets/gao-20-195g.pdf)
2. Reconcile bookings, delivery, recognized revenue and collections on different dates so a strong sales result cannot hide a missed cash date. [Model build](references/operating-financial-models.md)
3. Test staffed capacity during the actual window, including lead time and booked work. [Deployment test](examples/worked-decisions.md#acquisition-with-parent-distribution)
4. Solve for the condition that changes the choice and check whether the team can realistically reach it before cash or commitments bind. [Green Book](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026)
5. Keep the original case, budget and forecast separately identifiable. Record evidence and authority when linking an approved assumption to spending. [Handoff example](examples/same-context-comparison.md#three-replay-prompts)
6. Test a downside, a blank and a known reconciliation before using the result. [ICAEW spreadsheet principles](https://www.icaew.com/technical/technology/excel-community/20-principles-for-good-spreadsheet-practice-2024-edition)

## Connections

- [Company context](../company-context/SKILL.md). Resolve the requester, served scope, access and authority before choosing the finance view.
- [Financial resource decisions](../financial-resource-decisions/SKILL.md). Reuse the original affordability assumptions and reconciliations for finance-owned work.
- [AI business operations](../ai-business-operations/SKILL.md). Ask the service owner to verify workload costs and capacity before committing spend.
- [Commercial strategy](../commercial-strategy/SKILL.md). Ask the commercial owner to validate the eligible account set, price, credit and attainable selling motion.
- [Planning and goals](../planning-and-goals/SKILL.md). Send approved resource changes with their effective dates and displaced work to the planning lead.
- [Operating cadence](../operating-cadence/SKILL.md). Send a financial exception, evidence and decision deadline to the owner of the existing business review.
- [Cross-functional execution](../cross-functional-execution/SKILL.md). Send accepted deal dependencies or funded work and their readiness checks to the delivery owner.
- [Fundraising and capital](../fundraising-and-capital/SKILL.md). Send the downside funding requirement and latest start date to the private-company financing owner.
