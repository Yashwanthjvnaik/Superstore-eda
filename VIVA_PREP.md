# Viva Preparation: Superstore EDA

## 30-second pitch
"I analysed 9,994 order lines from a retail business, cleaned the data, explored sales, products, discounts, regions and customers with Pandas and Matplotlib, and found that the business grows 14.8% a year but its margin is flat at 12.5%, mainly because discounts above 20% lose money 97% of the time. Capping those discounts could add about $177K of profit, even if half of that demand were lost."

## Project questions
**1. Which dataset and why?** Superstore Sales. It has sales, profit, discount, category, region, customer and date columns, so it supports the full set of business questions. It is one of the two datasets recommended in the assignment.

**2. What cleaning did you do?** Checked nulls (none), duplicates (none), impossible values and date order. Converted dates from text, trimmed text columns, and created Year, Month, Ship Days, Cost, Profit Margin and Discount Band.

**3. Why did you keep outliers?** About 19% of lines are statistical profit outliers, but they are real transactions (large orders or deep discounts). Removing them would hide the exact problem the business needs to see.

**4. What is profit margin and why use it besides total profit?** Margin = profit divided by sales. Total profit shows size, margin shows efficiency. Furniture sells a lot but earns only 2.5% margin.

**5. What is your most important finding?** Discounts above 20%: they are 14% of order lines, lose money 97% of the time and total -$135K. Discounting is a decision the company controls, so it is the most actionable lever.

**6. Correlation of discount and profit is only about -0.22. Does that weaken the finding?** No. Correlation measures straight-line relationships. The effect is a threshold: profit is positive up to 20% discount and negative above it, which the band chart and the loss rate show clearly.

**7. How did you build the discount scenario?** I rebuilt each line's list price as Sales / (1 - Discount), applied a 20% discount, kept unit cost fixed, and tested demand retention from 100% to 0%. Profit rises in every case, even when all of those lines are lost, because they lose money today.

**8. What are the weaknesses of the scenario?** It assumes costs do not change and that demand retention is a simple percentage. It is an estimate, not a forecast; a real pricing experiment should confirm it.

**9. What is RFM?** Recency (days since last order), Frequency (number of orders), Monetary (total sales). I scored each 1 to 5 using quintiles and grouped customers into Champions, Loyal, Recent/Potential, At Risk and Needs Attention.

**10. What is the Pareto principle in your data?** The top 20% of customers give about 48% of sales, which is less concentrated than the classic 80/20. So the business is not dependent on a few big accounts.

**11. Why are some states loss-making?** The loss-making states discount about 34% on average versus 4% elsewhere. Heavy discounting is strongly linked to the losses, though this shows association rather than proof of cause.

**12. What would you do with more time?** Forecast monthly sales (time series), run a discount pricing experiment, and build an interactive Power BI or Tableau dashboard.

## Technical questions
**What does `groupby` do?** Splits data into groups, applies an aggregation (sum, mean) and combines the results, for example profit by region.

**What does `pd.cut` do?** Bins a numeric column into labelled ranges. I used it for Discount Band (0%, 1-20%, 21-40%, above 40%).

**Why `encoding="latin-1"`?** The CSV contains characters that are not valid UTF-8, so the default read fails.

**Why Matplotlib `savefig` with `bbox="tight"`?** It crops extra whitespace so charts are clean in the README and PDF.

**Mean vs median?** Mean is pulled by extreme values. Profit has large outliers, so I looked at loss rates and totals as well as averages.

**What is a rolling average?** The average of the last N periods. I used 3 months to smooth monthly noise and show the trend.

## Be ready to
- Open `eda.ipynb` and explain any chart in one sentence: what it shows, what it means, what to do.
- Change a number live (for example the discount cap `CAP = 0.20` in the scenario) and re-run.
- Say honestly what is estimate versus fact.
