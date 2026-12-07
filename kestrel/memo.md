# Memo: Returns model — what to do next week
To: Ritu Deshpande · From: [Ranga Sri Venkata Sai Gogineni]

**The decision.** Don't hold risky orders. Phone them before dispatch instead, and only the riskiest quarter of orders.

**The number.** The model cannot reach 95% accuracy, and I'd rather tell you now than the board later. About 11 in 100 orders come back, so a model that says "nothing will return" is already 89% accurate. Ours is also about 89%. It is much better at *ranking* risk: the top 50 orders it flags came back 68% of the time, against 11% overall. Treat it as a way to find the riskiest orders, not as a yes/no oracle. Most predictors of risk are cash on delivery, deep discounts, long promised delivery, customers with earlier returns, robot vacuums and water purifiers.

**The rupees.** Using Finance's figure of Rs 1,150 per return (not Rs 600): a confirmation call costs Rs 45 and prevented about 35% of returns in your spring pilot. On the last three months of data, calling the top ~23% of orders would have saved about Rs 33,000 net. Calling everyone saves almost nothing (about Rs 3,000). Holding is harder to justify: 12% of held orders cancel, and nothing shows holding stops a return. I could not cost it because margin per order is not in the pack.

**Shield customers.** They return about twice as often (19% vs 9%) but are your best customers. A friendly call suits them better than a hold, and Meenal will not hear complaints.

**Next week.** (1) Run calls on the flagged orders for one month, with a random 20% of flagged orders left uncalled so we measure the real effect. (2) Finance to give margin per order and the cost of a cancelled hold. (3) Tanmay to stop exporting service/pickup fields as of export day — they leak the answer. (4) Check the October gateway values at source.
