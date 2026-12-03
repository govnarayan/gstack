# Dated liquidity and spend release

Switch from monthly cash to dated flows when cash is near the floor or a material payment depends on a receipt. Reconcile restrictions and fix the starting balance and horizon.

1. Reconcile unrestricted cash by entity, account and permitted use. Treat collateral as restricted until evidence confirms release.
2. Mark each dated receipt, payment and financing action by status. Separate signed, evidenced and contingent amounts. Apply the owner's eligibility policy and show which assumed inflows the committed path excludes.
3. Order flows by actual settlement evidence. If ordering is unknown and the floor applies during the day, stress outflows settling first. Record the first breach, deepest shortfall, date and remaining gap after each supported change.
4. Test renegotiated timing separately until the actual counterparties accept it. Quantify any committed support needed by date. State how long support must be available and who can approve the supplier and financing changes.
5. Send Treasury the floor, earliest breach, funding amount and period of exposure. Send Procurement the specific revised term or hold condition. Re-run on updated bank and payment evidence before releasing spend.

Use the [dated liquidity replay](../scripts/dated_liquidity.py) with the [synthetic case](../assets/ai-application-example/dated-liquidity-case.json). The maximum shortfall is the minimum single retained injection required, under the stated path. If support is drawn and repaid more than once, build a separate financing schedule. Reconcile other cash flows outside this fixture before applying the method to a live Treasury decision.

Set a distinct `settlement_order` for every committed movement on a date when settlement evidence establishes the full sequence. Otherwise the replay applies the same-day stress. Moving an event to a different date clears its prior order.

When the monthly view disagrees, reconcile from its reported number to the unrestricted amount. Quantify each reclassification so Finance can correct the source schedule.
