# Same-context comparison

These are lightweight review prompts and acceptance criteria. Give either assistant the same company context and the same case data. The baseline assistant has no GStack files. The expected baseline column describes plausible advice, rather than measured output. A capable chat can reach any of the answers when prompted in detail. The skill earns its place by applying the checks without someone supplying the method again.

## Three replay prompts

| Context and prompt | Expected baseline | Evidence the skill should produce |
|---|---|---|
| 35-person private enterprise AI product. Use the standalone case. Which capacity investment would you release? | Compare profitability, deployment speed, and available cash. | Reproduce the $25,000 prepay funding gap and four-customer-month switch for staging. Exclude the high-return partner option pending delivery acceptance. Send funded start dates to Planning. |
| 150-person acquired enterprise AI product in a public parent. Use the acquisition case. What changed after close and should we buy deployment capacity? | Reforecast after comparing revenue and pipeline with plan. Consider adding implementation resources. | Preserve the separate approved deal, budget, prior forecast and actuals. Explain the $32,000 capacity variance and the $7,300 May cash gap. Route a dated choice to the existing review. |
| 70-person private AI product. Compare both rates using the worked commitment sensitivity data. | Compare the quoted rates, minimum commitment and estimated utilization. | Use contractual eligible volume of 80,000, identify the 100,000 switch and quantify the $1,200 penalty. Require billing-owner verification before requesting the commitment. |

### Observed acquisition replay

An independent assistant received the synthetic company premise, the raw inputs and the question from the table. It identified a deployment constraint, correctly reproduced April revenue, and conditioned new spend on the cash floor. Its initial calculation put the May shortfall for temporary delivery at $200.

The skill's monthly model carried the April collection base, May commissions, minimum compute spend and implementation costs through both scenarios. It reconciled the May shortfall to $7,300 and the budget-to-forecast revenue miss to $32,000. Both approaches held new spend pending sufficient funding or verified revised terms. The skill quantified the higher cash requirement. The comparison is a single observation.

## Module stress checks

| Module | Further requests using the same company facts | Increment the skill must add |
|---|---|---|
| Financial model | Explain profitable sales growth with flat collections. Rebuild a mixed seat and credit forecast. Reconcile customer cohorts after a parent transfer. | Trace signed to live to invoice to receipt. Check minimum-credit treatment. Preserve matched cohorts and eliminate internal transfers in the group view. |
| Capital allocation | Fund a second region. Buy infrastructure ahead of uncertain demand. Release staged hiring after a delay. | Price displaced work. Compare liquidity with economic return. Solve a cutoff-specific threshold and test available inputs against it. |
| Business economics | Price a review-intensive tier. Evaluate seat-to-usage migration. Compare parent offer and standalone sales. | Replay the expensive customer tail, measure renewal exposure and attribute incremental group contribution after incentives. |
| Forecast ownership | Replace a missed receipt. Explain offsetting product misses. Carry booked work into the next quarter. | Date the cash trough, reconcile component variance on a comparable basis and require destination capacity before treating a slip as recovery. |
| Acquisition finance | Convert synergies to next year's budget. Decide whether to expand an acquired product's channel. Review minority follow-on funding. | Reconcile one-time costs and recurring savings, test accepting owners and avoid assumptions about reporting or control rights. |

## Additional AI finance checks

An independent assistant answered the [three case prompts](../assets/ai-application-example/decision-cases.json) from the raw facts. The team then checked them against the skill methods. Both approaches reached the same decisions. The skill adds specific checks and a record another person can reproduce.

| Case | Unassisted answer | Additional check from the skill |
|---|---|---|
| Owned compute | Declined on monthly P&L and separated the $800k order-date cash exposure from ongoing expense. | Solve for about 4.88m monthly owned attempts to break even on P&L. The 2.4m usable capacity makes that unreachable. Test separately whether the lower cash-only threshold survives credit expiry and debt service. |
| Annual SaaS billing and usage | Correctly got $150k recognized revenue, $810k receivables, $660k deferred revenue and $45k January net cash use. | Preserve the invoice cohort and due date in the finance schedules. Show the February collections dependency and let the owner verify receipt before committing payroll cash. |
| Parent-channel growth | Correctly found $210k net contribution and $10k extra quarterly contribution from contractors. Flagged parent funding as unapproved. | Keep the standalone exclusion and payout basis in the bridge record. Require a named delivery owner and funded date for the three accelerated slots. Compare quarterly acceleration with lifetime incrementality before permanent hiring. |

The sample shows repeatable checks and some added depth. It does not establish a higher answer-quality rate across assistants or finance tasks.

## Acquisition lifecycle replay

Two independent assistants received the same [synthetic acquisition packet](../assets/ai-application-example/acquisition-lifecycle-case.md) and were asked for phase decisions, owners, fallbacks and thresholds. One used the updated skill and the other used the case alone. Both found the $8.70m bid ceiling, chose the Day 1 billing fallback, found the $105k supported contribution and the $100k liquidity gap, and held the next wave. This was a tie on the principal decisions and arithmetic.

The skill-assisted run also called out the no-close case, the $160k of contribution dependent on eight unsupported go-lives, and reconciliation to the frozen deal case, funded budget and actuals. The [worked lifecycle](acquisition-lifecycle.md) gives those decisions a common record.

The same two assistants then got a shorter brief about a signed AI deal and six weeks to close. It described a joint selling proposal, a quoted 20% compute discount, and the target founder's view that two major renewals depend on the incumbent vendor and support team. Both assistants recommended preserving support and the incumbent on Day 1 and piloting the channel. The skill-assisted answer requested written discount eligibility, stranded-commitment costs, a pre-close review by Legal, dated deployment slots and seller credit. This pair of runs shows what evidence the skill surfaced and where the recommendations converged. The follow-up used the same assistants, so it does not measure performance on a fresh sample.

## Dated liquidity stress case

The [supplier collateral case](../assets/ai-application-example/dated-liquidity-case.json) puts a second question behind the monthly close. Can the team fund the proposed commitment on the day the payment settles?

| Path | First breach | Minimum retained support required |
|---|---|---:|
| Committed collateral date | May 6, when available cash hits $830k | $70k by May 6, with $30k still needed at May 28 |
| Proposed May 11 collateral date | $870k on May 28 | $30k due that day, contingent on supplier consent |

Cash closes at $870k unrestricted and $295k restricted. Counting the supplier collateral as unrestricted explains a $985k apparent close. Keep the disputed receipt out until collection is confirmed.

The independent case-only answer found both breaches and sized support correctly. The skill replay agreed, preserves each dated movement, and checks what happens when same-day receipts settle after payments. This case is a decision and arithmetic tie.

Hold the commitment until Treasury confirms dated support. Confirm supplier consent before relying on the later payment date.

## Minimum-spend routing stress case

In the [routing case](../assets/ai-application-example/commitment-routing-case.json), serving the same volume on the incumbent costs $112k. Moving all 550,000 eligible workloads raises that to $118k and strands $12k of the incumbent commitment.

The case-only answer and the [routing replay](../scripts/commitment_routing.py) found the same economic optimum. Redirect 400,000 monthly workloads at a $109k total cost, subject to service validation at that load. Savings reach zero at 250,000 and 450,000.

The replay makes the optimum easy to recalculate. A quality cap at 240,000 makes activation uneconomic. At a verified 350,000 cap, activate only up to that limit, for $2k monthly savings. The original case is a tie on both recommendation and arithmetic.

## Shared cash and staffing stress case

The [allocation case](../assets/ai-application-example/portfolio-allocation-case.json) asks which projects to fund when individual business cases share cash and delivery slots. The case-only answer and [allocation replay](../scripts/portfolio_allocation.py) agreed on the current and proposed portfolios.

| June payment moved to July | Feasible choice | Incremental contribution |
|---|---|---:|
| None under approved terms | Enterprise deployment and churn rescue | $385k |
| $10k | Cloud commitment with churn rescue | $415k |
| $40k | Parent channel and cloud commitment | $420k |
| $130k | Enterprise deployment with cloud commitment | $490k |

The proposed $45k payment shift is conditional. It would select cloud commitment and parent channel, increasing contribution by $35k. The $130k option remains a mathematical threshold outside the discussed terms. Treasury still checks the settlement dates and the supplier must accept the revised payment.

The replay records how the preferred bundle changes as cash or staffing changes. Both answers independently found the same decision and thresholds. The assisted answer quantified the preferred proposal's $5k June headroom and called for Delivery to reconfirm staffed slots.

In the separate assisted liquidity answer, the analyst sized both cash breaches correctly and omitted the source bridge from the $985k apparent closing balance. The dated liquidity guidance now expressly requires that reconciliation.

## Acquisition source-packet stress case

The [source packet](../assets/ai-application-example/acquisition-source-packet.md) contains conflicting release signals from Sales, Purchasing and Treasury. Both answers traced 60 signatures to 34 incremental accounts after overlapping exclusions and then to 26 approved go-lives. Both held the release.

At 26 go-lives, the case supports $105k of group contribution after incentive and supplier costs. The countersigned payment change moves the first modeled breach to July 12, when projected available cash reaches $800k. Secured funding must cover the $100k gap before that day's payout.

The assisted answer supplied the 21-go-live contribution break-even and spent time on a possible second payout the packet did not establish. The case-only answer was more direct. The skill now asks Finance to tie incentive costs to payment records and name the specific ambiguity before expanding the cash scope.

## Held-out portfolio reforecast

The [reforecast packet](../assets/ai-application-example/portfolio-reforecast-packet.md) was evaluated by both arms with the same facts. Each reconciled $1.710m of group revenue to the separate entity figure, and reconciled the shortfalls against the deal model, funded budget and August forecast.

Both kept $168k of October launch revenue in base, $84k in the staffing-conditional case, and rejected the $90k contractor block. The assisted answer added a $54k break-even block cost for the three eligible launches and separated recognized revenue from collections. The case-only answer added a helpful bridge between successive forecast versions.

The fifth case also ties on the core decision and arithmetic. The new acquisition guidance did not need to resolve a duplicate payout on this packet, so that specific repair remains unevaluated on a held-out case.
