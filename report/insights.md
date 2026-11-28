# Business Insight Report: Superstore Sales

**Scope:** 9,994 order lines, Jan 2014 to Dec 2017, 793 customers, 5,009 orders.
**Totals:** $2,297,201 sales, $286,397 profit, 12.5% margin.
**Tools:** Python, Pandas, Matplotlib. Currency: US dollars.

## Executive summary
- The business grew sales **14.8% a year** (2014 to 2017) but margin stayed flat at about 12%, so growth is not becoming more profitable.
- The biggest profit leak is **discounting above 20%**: 14% of order lines, but they lose $135,376 in total and are loss-making 97% of the time.
- Capping discounts at 20% could add roughly **$177,284** of profit even if half of that demand were lost (see scenario).
- Tables (-$17,725), Bookcases (-$3,473), Supplies (-$1,189) lose money overall and Furniture earns only 2.5% margin.
- Nov, Dec, Sep generate 43% of sales, and Central is the weakest region (7.9% margin).

## Finding 1: Sales grow every year, margin does not
**Observation:** Sales were $484,247 in 2014 and $733,215 in 2017 (14.8% a year). Margin moved only between 10.2% and 13.4%.
**Evidence:** `images/01_monthly_trend.png`, `images/02_yearly_growth.png`
**Recommendation:** Add profit margin next to revenue in every monthly review, and set a margin floor per category so extra sales are not bought with extra discounts.

## Finding 2: Discounts above 20% destroy profit
**Observation:** Order lines discounted above 20% lose money 96.8% of the time with a -37.3% margin. Lines at 20% or below lose money 6.1% of the time with a 21.8% margin. Together the deep-discount lines lose $135,376.
**Evidence:** `images/06_discount_impact.png`, `images/17_discount_cap_scenario.png`
**Recommendation:** Cap discounts at 20% unless a manager approves. In the scenario, profit rises by $177,284 with 50% demand retained and still rises by $135,376 if all of that demand is lost. Test bundles or free shipping instead of price cuts.

## Finding 3: Tables, Bookcases and Supplies lose money, and Furniture margin is thin
**Observation:** Tables (-$17,725), Bookcases (-$3,473), Supplies (-$1,189) lose money overall. Tables are discounted 26% on average. Furniture earns 2.5% margin versus 17.4% for Technology and 17.0% for Office Supplies. Copiers is the best sub-category at $55,618.
**Evidence:** `images/04_subcategory_profit.png`, `images/05_sales_vs_margin.png`, `images/07_discount_by_subcategory.png`
**Recommendation:** Reprice or reduce discounts on Tables and Bookcases first, review supplier costs for Supplies, and shift promotion budget toward Technology and Office Supplies.

## Finding 4: Central region and a group of states lose money through heavy discounting
**Observation:** West has the best margin (14.9%) and Central the weakest (7.9%). 10 states lose money overall; the worst are Texas (-$25,729), Ohio (-$16,971), Pennsylvania (-$15,560). Loss-making states discount 34% on average versus 4% elsewhere.
**Evidence:** `images/08_region_state.png`, `images/09_state_discount_vs_margin.png`, `images/10_category_region_heatmap.png`
**Recommendation:** Set state-level discount limits starting with the three worst states, and copy the pricing practice of the West region.

## Finding 5: Sales are seasonal and customer value is spread widely
**Observation:** Nov, Dec, Sep generate 42.9% of annual sales (an even spread would be 25%). The top 20% of customers bring 48% of sales, so revenue is not dependent on a few accounts; 146 customers are in the At Risk RFM group.
**Evidence:** `images/03_seasonality.png`, `images/12_rfm_segments.png`, `images/13_pareto.png`
**Recommendation:** Build stock and staffing ahead of the peak months, run planned promotions in the slow months, and launch a win-back campaign for At Risk customers.

## Supporting analysis
- Customer segments: `images/11_customer_segments.png`; best and worst products: `images/14_top_bottom_products.png`; shipping: `images/15_shipping.png`; correlation: `images/16_correlation.png`; dashboard: `images/18_dashboard.png`.
- Average delivery time is 4.0 days and margin is similar across ship modes, so shipping is not a profit driver.
- 301 of 1850 products lose money overall.

## Method and limitations
- Cleaning: removed duplicates (none found), parsed dates, trimmed text, added Year, Month, Ship Days, Cost, Margin and Discount Band. Outliers were kept as real transactions.
- The scenario assumes unit cost stays fixed and models demand retention in steps; it is an estimate, not a forecast.
- Data covers one retailer over four years and shows correlation, not proof of cause: for example, heavy discounts may also be applied to products that were already struggling.
- Amounts are US dollars; there is no cost or inventory data beyond profit, so margin analysis is at the order-line level.
