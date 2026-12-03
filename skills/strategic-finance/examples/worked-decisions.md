# Worked strategic finance decisions

All companies, periods and values here are synthetic. The [standalone input](standalone.json) and [acquisition input](acquisition.json) use the same model. Run either from the repository root:

```text
python skills/strategic-finance/scripts/operating_model.py skills/strategic-finance/examples/standalone.json
python skills/strategic-finance/scripts/operating_model.py skills/strategic-finance/examples/acquisition.json
python -m unittest discover -s skills/strategic-finance/tests
```

The [operating model workbook](operating-model.xlsx) holds the same cases as live formulas. Pick a scenario ID on Review. Checks compares the workbook's revenue, contribution, lowest cash and backlog with the Python replay.

The fixture uses billable consumption, full-month billing from go-live, next-month collections and same-month spend. Compute is a minimum-spend floor, with overage at the modeled variable cost. Gross profit deducts modeled compute. Contribution also deducts cash payroll, commissions and one-time project costs and includes modeled savings. It is an operating comparison under stated assumptions. Adapt the method for lagged or partial billing, cost classification, payables, working capital and live accounting.

## Standalone AI product

The founder of an enterprise AI service is reviewing a customer onboarding investment. The company has 35 employees, four live customers, two staffed go-live slots per month and a cash floor of $30,000. Bookings rise in May, but the delivery ceiling leaves June and July revenue unchanged absent more staffed slots. A higher bookings forecast alone grows backlog.

| Alternative through July | Contribution vs current | Lowest cash | Decision |
|---|---:|---:|---|
| Current capacity | $0 | $41,000 | Feasible, with nine signed customers in ending backlog |
| Prepay expanded capacity in April | +$12,000 | $5,000 | Requires $25,000 more funding before the trough |
| Stage expansion from June | +$8,000 | $41,000 | Eligible for approval if the staged staffing and customer dates hold |
| Use unconfirmed partner capacity | +$30,000 | $38,000 | Hold pending written provider acceptance |

The best contribution among the illustrative options is unavailable until the provider confirms. The staged option improves modeled contribution by $8,000 and lowers July cash by $8,000. It also adds $16,000 of closing receivables. Those differences reconcile. Here, four extra deployments create six additional live customer-months. At $3,000 contribution per customer-month before added payroll, those months generate $18,000 against $10,000 of incremental payroll. Four live customer-months are the economic break-even in indivisible units, given the modeled price, cost and usage. Test that staffing can still supply them before release. Forecast owner sends the accepted dates and cash restriction to Planning.

## Acquisition with parent distribution

An established acquirer buys a venture-backed, 150-person enterprise AI service. Its thesis depends on the parent's distribution and the acquired company's implementation capacity. The synthetic parent pipeline has eight eligible opportunities per month. The approved deal case assumes four will attach, and all can deploy that month. The receiving team funds three slots per month. Cash commissions are incurred on bookings. The approved deal and first approved budget remain separate model versions.

| Deal assumption | Bridge into the funded plan | Receiving owner and evidence |
|---|---|---|
| A-01. Eight eligible deals and four attachments each month | Preserve eligible set and commission per booked deal | Sales confirms the opportunity population, credit and payout terms |
| A-02. Four monthly go-lives | Fund three slots and retain the original shortfall in the deal bridge | Services confirms dated capacity and the work it can accept |
| A-03. $10,000 one-time integration cost in April | Move to $16,000 in April and $3,000 in May | Integration lead and Finance confirm scope, fiscal dates and funding |
| A-04. $3,500 monthly recurring savings starting May | Move first savings to June | Cost owner confirms shutoff or payroll evidence |
| A-05. Billable workload at $4 per unit and one-month collections | Keep assumptions and map revenue, receivables and receipts separately | Finance confirms contract evidence and reconciles cash |

April actuals show five bookings and one deployment. Budget called for four bookings and three deployments. Reported in the synthetic close file, revenue is $24,000 against a $32,000 budget and gross margin is 64.58% against 73.44%. Cash ends at $102,500. Sales volume beat budget and the capacity bottleneck explains the four-month revenue miss. The modeled bridge is $200,000 budget less $32,000 from usable deployment capacity to $168,000 current forecast. Changed demand adds to backlog and contributes zero revenue in this bridge order. Compared with the approval case, the forecast revenue gap is $72,000.

Temporary delivery adds $26,000 contribution across the horizon and still drives May cash to $77,700. Hold the request against the $85,000 floor. The funding approver could consider verified terms that move at least $7,300 of the May cash outflow past the trough, then re-run all periods. Recheck signed demand and specific deployment slots before modifying the forecast. The prepay option needs $38,800 of funding at its trough. Unconfirmed parent staffing is also ineligible. Bring the cash gap, assumptions A-02 and A-05, and the last usable decision date to the existing leadership review. Keep the seven-customer backlog visible until the slots are supported.

## Commitment sensitivity

An AI product has an on-demand quote at $0.06 per eligible task. A second quote is $0.04 per eligible task with a $6,000 monthly minimum. On the same scope and same service level, the commitment matches on-demand at 100,000 eligible tasks. At 80,000, it costs $1,200 more. At 120,000, it saves $1,200. Historical total work was 120,000 tasks, of which only 80,000 meet the quote terms. Use 80,000 as the volume in the deal comparison. Include any excluded cost that changes between offers. Confirm eligibility with the billing owner before giving Procurement a capacity recommendation.
