# Superstore Sales: Exploratory Data Analysis

**Data Analyst Intern | Project 1 (Beginner)** | Python, Pandas, Matplotlib

A complete exploratory data analysis of a retail business dataset, ending in a **business insight report with 5 key findings**, a what-if profit scenario, customer (RFM) segmentation and an executive dashboard.

![Executive dashboard](images/18_dashboard.png)

## Headline results
| Metric | Value |
|---|---|
| Sales / Profit / Margin | $2.30M / $286K / 12.5% |
| Sales growth | 14.8% a year (2014 to 2017), margin flat |
| Biggest profit leak | Discounts above 20%: 14% of order lines, they lose $135K |
| Loss-making sub-categories | Tables, Bookcases, Supplies |
| Weakest region | Central (7.9% margin); 10 states lose money |
| Discount cap scenario | +$177K profit even if half the demand is lost |

## The 5 key findings
1. **Sales grow every year, margin does not.** Sales rose 14.8% a year but margin stayed between 10% and 13%.
2. **Discounts above 20% destroy profit.** Those lines lose money 97% of the time (margin -37%), versus 22% margin at 20% or below.
3. **Tables, Bookcases and Supplies lose money**, and Furniture earns only 2.5% margin versus 17% for Technology. Tables are discounted 26% on average.
4. **Central region and ten states lose money through heavy discounting.** Loss-making states discount 34% on average versus 4% elsewhere.
5. **Sales are seasonal** (Sep, Nov, Dec = 43% of sales) and revenue is spread across many customers; 146 customers are "At Risk" and worth a win-back campaign.

Each finding has the observation, evidence (chart) and a business recommendation in [`report/insights.md`](report/insights.md) and the PDF [`report/Business_Insight_Report.pdf`](report/Business_Insight_Report.pdf).

![Discount impact](images/06_discount_impact.png)

## Dataset
**Superstore Sales Dataset** (Kaggle, vivek468): https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
9,994 order lines, 793 customers, 2014 to 2017, US dollars. The CSV is included in `data/`.

## Project structure
```
superstore-eda/
├── eda.ipynb              # main analysis, fully executed, with explanations
├── eda.py                 # same analysis as a script
├── make_pdf.py            # builds the PDF report
├── data/                  # Sample - Superstore.csv
├── images/                # 19 charts (00 to 18)
├── report/
│   ├── insights.md        # business insight report (5 findings)
│   ├── Business_Insight_Report.pdf
│   └── cleaned_data.csv
├── VIVA_PREP.md           # questions and answers for the viva
└── requirements.txt
```

## How to run
```bash
pip install -r requirements.txt
jupyter notebook eda.ipynb          # run all cells
# or
python eda.py                       # regenerates images/ and report/insights.md
python make_pdf.py                  # regenerates the PDF
```

## What the analysis covers
1. **Data quality:** nulls, duplicates, impossible values, date checks, outlier policy
2. **Cleaning and features:** dates, Year/Month, Ship Days, Cost, Margin, Discount Band
3. **Time:** monthly trend with 3-month average, yearly growth and margin, seasonality
4. **Products:** sub-category profit and margin, sales vs margin bubble chart, top and bottom products
5. **Discounts:** scatter, average profit by discount level, loss rate by band, discount by sub-category
6. **Geography:** region, states, discount vs margin by state, category by region heatmap
7. **Customers:** segments, RFM groups, Pareto concentration
8. **Shipping and correlation**
9. **What-if scenario:** cap discounts at 20% with demand-retention sensitivity
10. **Executive dashboard** and written findings

## Limitations
Correlation is not causation, the scenario assumes fixed unit cost, and the data covers one retailer over four years. See the report for details.

## Tools
Python 3, Pandas, NumPy, Matplotlib, ReportLab. AI-assisted code review (CIA) used during testing and documentation.
