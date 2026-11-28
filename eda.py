"""
Superstore Sales EDA (script version of eda.ipynb)
Usage: python eda.py ["data/Sample - Superstore.csv"]
Writes images/*.png, report/insights.md, report/cleaned_data.csv
"""

import os, sys, warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
warnings.filterwarnings("ignore")

for folder in ("images", "report"):
    os.makedirs(folder, exist_ok=True)

BLUE, GREEN, RED, ORANGE, GREY = "#2b5c8a", "#1b9e77", "#d6453d", "#f2a541", "#8a8f98"
plt.rcParams.update({
    "figure.dpi": 100, "savefig.dpi": 150, "savefig.bbox": "tight",
    "axes.grid": True, "grid.alpha": .25, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 12, "font.size": 10,
})

def usd(x, pos=None):
    """Short currency label: $1.2M, $45K, -$300"""
    sign, x = ("-" if x < 0 else ""), abs(x)
    if x >= 1e6: return f"{sign}${x/1e6:.1f}M"
    if x >= 1e3:
        v = x / 1e3
        txt = f"{v:.1f}".rstrip("0").rstrip(".") if v < 10 else f"{v:.0f}"
        return f"{sign}${txt}K"
    return f"{sign}${x:.0f}"

def money(v):
    return f"-${abs(v):,.0f}" if v < 0 else f"${v:,.0f}"

USD = mtick.FuncFormatter(usd)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

CANDIDATES = [a for a in sys.argv[1:] if a.endswith(".csv")] + ["data/Sample - Superstore.csv", "Sample - Superstore.csv"]
DATA = next(p for p in CANDIDATES if os.path.exists(p))
raw = pd.read_csv(DATA, encoding="latin-1")   # file contains non-UTF8 characters
print("Rows, columns:", raw.shape)
raw.head()

quality = pd.DataFrame({"dtype": raw.dtypes.astype(str), "nulls": raw.isna().sum(), "unique values": raw.nunique()})
print("Duplicate rows        :", raw.duplicated().sum())
print("Rows with Sales <= 0  :", (raw["Sales"] <= 0).sum())
print("Discount range        :", raw["Discount"].min(), "to", raw["Discount"].max())
print("Missing values (total):", int(raw.isna().sum().sum()))
quality

df = raw.drop_duplicates().copy()
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")
df = df.dropna(subset=["Order Date"])
text_cols = df.select_dtypes("object").columns
df[text_cols] = df[text_cols].apply(lambda s: s.str.strip())

df["Year"] = df["Order Date"].dt.year
df["Month"] = df["Order Date"].dt.month
df["YearMonth"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
df["Ship Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
df["Cost"] = df["Sales"] - df["Profit"]
df["Profit Margin %"] = np.where(df["Sales"] != 0, df["Profit"] / df["Sales"] * 100, 0)
df["Discount Band"] = pd.cut(df["Discount"], [-0.01, 0, 0.2, 0.4, 1.0], labels=["0%", "1-20%", "21-40%", ">40%"])
df["Loss Making"] = df["Profit"] < 0

q1, q3 = df["Profit"].quantile([.25, .75])
iqr_outliers = ((df["Profit"] < q1 - 1.5 * (q3 - q1)) | (df["Profit"] > q3 + 1.5 * (q3 - q1))).mean() * 100
print(f"Ship date before order date: {(df['Ship Days'] < 0).sum()} rows")
print(f"Profit outliers (IQR rule) : {iqr_outliers:.1f}% of lines (kept, they are real transactions)")
print("Clean dataset shape        :", df.shape)
df.to_csv("report/cleaned_data.csv", index=False)
df[["Sales", "Quantity", "Discount", "Profit", "Ship Days"]].describe().round(2)

total_sales, total_profit = df["Sales"].sum(), df["Profit"].sum()
overall_margin = total_profit / total_sales * 100
n_orders, n_customers = df["Order ID"].nunique(), df["Customer ID"].nunique()
aov = total_sales / n_orders

kpis = [("Total Sales", usd(total_sales)), ("Total Profit", usd(total_profit)),
        ("Profit Margin", f"{overall_margin:.1f}%"), ("Orders", f"{n_orders:,}"),
        ("Customers", f"{n_customers:,}"), ("Avg Order Value", f"${aov:,.0f}")]
fig, axes = plt.subplots(1, 6, figsize=(14, 1.9))
for ax, (label, value) in zip(axes, kpis):
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="#f4f7fb", ec="#d0d7e2", lw=1.2))
    ax.text(.5, .58, value, ha="center", va="center", fontsize=20, fontweight="bold", color=BLUE, transform=ax.transAxes)
    ax.text(.5, .2, label, ha="center", va="center", fontsize=10, color=GREY, transform=ax.transAxes)
fig.savefig("images/00_kpis.png")
plt.close('all')

monthly = df.groupby("YearMonth")[["Sales", "Profit"]].sum()
monthly["Sales (3M avg)"] = monthly["Sales"].rolling(3).mean()

fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(monthly.index, monthly["Sales"], color=BLUE, alpha=.35, lw=1.5, label="Monthly sales")
ax.plot(monthly.index, monthly["Sales (3M avg)"], color=BLUE, lw=2.6, label="Sales, 3-month average")
ax.plot(monthly.index, monthly["Profit"], color=GREEN, lw=2, label="Monthly profit")
peak = monthly["Sales"].idxmax()
ax.annotate(f"Peak: {usd(monthly['Sales'].max())}\n({peak:%b %Y})", (peak, monthly["Sales"].max()),
            xytext=(-95, -5), textcoords="offset points", arrowprops=dict(arrowstyle="->", color=GREY), fontsize=9)
ax.yaxis.set_major_formatter(USD)
ax.set(title="Monthly Sales and Profit (2014 to 2017)", xlabel="", ylabel="Amount")
ax.legend(loc="upper left")
fig.savefig("images/01_monthly_trend.png")
plt.close('all')

yearly = df.groupby("Year").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
yearly["Margin %"] = yearly["Profit"] / yearly["Sales"] * 100
yearly["Sales YoY %"] = yearly["Sales"].pct_change() * 100
yearly["Profit YoY %"] = yearly["Profit"].pct_change() * 100

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
x = np.arange(len(yearly)); w = .38
b1 = axes[0].bar(x - w/2, yearly["Sales"], w, color=BLUE, label="Sales")
b2 = axes[0].bar(x + w/2, yearly["Profit"], w, color=GREEN, label="Profit")
axes[0].bar_label(b1, labels=[usd(v) for v in yearly["Sales"]], fontsize=8, padding=2)
axes[0].bar_label(b2, labels=[usd(v) for v in yearly["Profit"]], fontsize=8, padding=2)
axes[0].set_xticks(x); axes[0].set_xticklabels(yearly.index); axes[0].yaxis.set_major_formatter(USD)
axes[0].set(title="Yearly Sales and Profit"); axes[0].legend()
axes[1].plot(yearly.index, yearly["Margin %"], marker="o", color=ORANGE, lw=2.5)
for yr, m in yearly["Margin %"].items():
    axes[1].annotate(f"{m:.1f}%", (yr, m), textcoords="offset points", xytext=(0, 8), ha="center")
axes[1].axhline(overall_margin, color=GREY, ls="--", lw=1)
axes[1].set_xticks(yearly.index); axes[1].set_ylim(0, yearly["Margin %"].max() * 1.35)
axes[1].yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
axes[1].set(title="Profit Margin by Year (dashed = overall)")
fig.savefig("images/02_yearly_growth.png")
plt.close('all')

y0, y1 = yearly.index.min(), yearly.index.max()
cagr = ((yearly.loc[y1, "Sales"] / yearly.loc[y0, "Sales"]) ** (1 / (y1 - y0)) - 1) * 100
print(f"Takeaway: sales grew at {cagr:.1f}% a year ({y0} to {y1}), but margin stayed in the "
      f"{yearly['Margin %'].min():.1f}% to {yearly['Margin %'].max():.1f}% range: growth has not improved profitability.")
yearly.round(1)

season = df.groupby("Month")["Sales"].sum()
season_share = season / season.sum() * 100
top3 = season.nlargest(3).index
fig, ax = plt.subplots(figsize=(10, 4.3))
bars = ax.bar(MONTHS, season_share.values, color=[BLUE if m in top3 else "#b9c7d8" for m in season.index])
ax.bar_label(bars, labels=[f"{v:.1f}%" for v in season_share.values], fontsize=8, padding=2)
ax.axhline(100 / 12, color=GREY, ls="--", lw=1); ax.text(11.45, 100 / 12 + .2, "even split", ha="right", color=GREY, fontsize=8)
ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set(title="Share of Total Sales by Calendar Month", ylabel="% of all sales")
fig.savefig("images/03_seasonality.png")
plt.close('all')
top3_names = ", ".join(MONTHS[m - 1] for m in sorted(top3, key=lambda m: -season[m]))
top3_share = season_share[top3].sum()
print(f"Takeaway: {top3_names} generate {top3_share:.1f}% of sales (an even spread would be 25%). "
      f"Jan and Feb are the weakest months.")

cat = df.groupby("Category").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
cat["Margin %"] = cat["Profit"] / cat["Sales"] * 100

sub = df.groupby(["Category", "Sub-Category"]).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"),
                                                   AvgDiscount=("Discount", "mean")).reset_index()
sub["Margin %"] = sub["Profit"] / sub["Sales"] * 100
sub = sub.sort_values("Profit")

fig, axes = plt.subplots(1, 2, figsize=(13, 6.3), sharey=True)
colors = [RED if v < 0 else GREEN for v in sub["Profit"]]
axes[0].barh(sub["Sub-Category"], sub["Profit"], color=colors)
axes[0].xaxis.set_major_formatter(USD); axes[0].set(title="Total Profit by Sub-Category", xlabel="Profit")
axes[1].barh(sub["Sub-Category"], sub["Margin %"], color=colors)
axes[1].axvline(overall_margin, color=GREY, ls="--", lw=1)
axes[1].xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
axes[1].set(title="Profit Margin by Sub-Category (dashed = overall)", xlabel="Margin")
fig.savefig("images/04_subcategory_profit.png")
plt.close('all')

fig, ax = plt.subplots(figsize=(9, 6))
ax.scatter(sub["Sales"], sub["Margin %"], s=sub["Profit"].abs() / 60 + 30, c=colors, alpha=.75, edgecolor="white")
for _, r in sub.iterrows():
    ax.annotate(r["Sub-Category"], (r["Sales"], r["Margin %"]), xytext=(6, 5), textcoords="offset points", fontsize=8)
ax.axhline(0, color="k", lw=.8)
ax.xaxis.set_major_formatter(USD); ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set(title="Sales Volume vs Margin (bubble size = absolute profit)", xlabel="Total sales", ylabel="Profit margin")
fig.savefig("images/05_sales_vs_margin.png")
plt.close('all')

losers = sub[sub["Profit"] < 0].sort_values("Profit")
top_sub = sub.iloc[-1]
print("Takeaway: " + ", ".join(f"{r['Sub-Category']} ({money(r['Profit'])})" for _, r in losers.iterrows())
      + f" lose money overall. {top_sub['Sub-Category']} is the most profitable ({money(top_sub['Profit'])}). "
      f"Furniture earns only {cat.loc['Furniture', 'Margin %']:.1f}% margin vs {cat.loc['Technology', 'Margin %']:.1f}% for Technology.")
cat.round(1)

bands = df.groupby("Discount Band", observed=True).agg(Lines=("Profit", "size"), AvgProfit=("Profit", "mean"),
                                                       LossRate=("Loss Making", "mean"),
                                                       Sales=("Sales", "sum"), Profit=("Profit", "sum"))
bands["Margin %"] = bands["Profit"] / bands["Sales"] * 100
bands["LossRate"] *= 100
by_disc = df.groupby("Discount")["Profit"].mean()

rng = np.random.default_rng(42)
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
jitter = rng.uniform(-.012, .012, len(df))
axes[0].scatter(df["Discount"] * 100 + jitter * 100, df["Profit"], s=6, alpha=.18, color=BLUE)
axes[0].axhline(0, color=RED, lw=1.2)
axes[0].set_ylim(-1500, 1500)
axes[0].yaxis.set_major_formatter(USD)
axes[0].set(title="Every Order Line: Discount vs Profit", xlabel="Discount %", ylabel="Profit (axis clipped at +/-$1,500)")
labels = [f"{int(d * 100)}%" for d in by_disc.index]
axes[1].bar(labels, by_disc.values, color=[RED if v < 0 else GREEN for v in by_disc.values])
axes[1].axhline(0, color="k", lw=.8); axes[1].yaxis.set_major_formatter(USD)
axes[1].set(title="Average Profit per Line by Discount Level", xlabel="Discount")
axes[1].tick_params(axis="x", labelsize=8)
bars = axes[2].bar(bands.index.astype(str), bands["LossRate"], color=ORANGE)
axes[2].bar_label(bars, labels=[f"{v:.0f}%" for v in bands["LossRate"]], padding=2)
axes[2].yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
axes[2].set(title="Share of Order Lines That Lose Money", xlabel="Discount band")
fig.savefig("images/06_discount_impact.png")
plt.close('all')

hi, lo = df[df["Discount"] > .2], df[df["Discount"] <= .2]
hi_loss, lo_loss = hi["Loss Making"].mean() * 100, lo["Loss Making"].mean() * 100
hi_margin, lo_margin = hi["Profit"].sum() / hi["Sales"].sum() * 100, lo["Profit"].sum() / lo["Sales"].sum() * 100
corr_dp = df["Discount"].corr(df["Profit"])
print(f"Takeaway: lines discounted above 20% lose money {hi_loss:.0f}% of the time (margin {hi_margin:.1f}%), "
      f"versus {lo_loss:.0f}% at 20% or below (margin {lo_margin:.1f}%). They are {len(hi) / len(df) * 100:.0f}% of lines "
      f"but destroy {money(abs(hi['Profit'].sum()))} of profit.")
bands.round(1)

sub_disc = df.groupby("Sub-Category").agg(AvgDiscount=("Discount", "mean"), Profit=("Profit", "sum")).sort_values("AvgDiscount")
fig, ax = plt.subplots(figsize=(9, 5.5))
bars = ax.barh(sub_disc.index, sub_disc["AvgDiscount"] * 100, color=[RED if v < 0 else BLUE for v in sub_disc["Profit"]])
ax.bar_label(bars, labels=[f"{v * 100:.0f}%" for v in sub_disc["AvgDiscount"]], padding=3, fontsize=8)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set(title="Average Discount by Sub-Category (red = loses money overall)", xlabel="Average discount")
fig.savefig("images/07_discount_by_subcategory.png")
plt.close('all')
worst3 = sub_disc.sort_values("AvgDiscount", ascending=False).head(3)
print("Takeaway: the most heavily discounted sub-categories are " +
      ", ".join(f"{i} ({r['AvgDiscount'] * 100:.0f}%)" for i, r in worst3.iterrows()) +
      ". The loss-making ones are among them: discounting, not demand, is the likely cause.")

reg = df.groupby("Region").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDiscount=("Discount", "mean"))
reg["Margin %"] = reg["Profit"] / reg["Sales"] * 100
state_stats = df.groupby("State").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDiscount=("Discount", "mean"))
state_stats["Margin %"] = state_stats["Profit"] / state_stats["Sales"] * 100
st = state_stats["Profit"].sort_values()
bw = pd.concat([st.head(8), st.tail(8)])

fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
reg_sorted = reg.sort_values("Margin %")
b = axes[0].bar(reg_sorted.index, reg_sorted["Margin %"], color=[RED if v < overall_margin else GREEN for v in reg_sorted["Margin %"]])
axes[0].bar_label(b, labels=[f"{v:.1f}%" for v in reg_sorted["Margin %"]], padding=2)
axes[0].axhline(overall_margin, color="k", ls="--", lw=1)
axes[0].yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
axes[0].set(title="Profit Margin by Region (dashed = overall)")
axes[1].barh(bw.index, bw.values, color=[RED if v < 0 else GREEN for v in bw.values])
axes[1].xaxis.set_major_formatter(USD); axes[1].set(title="Bottom 8 and Top 8 States by Profit")
fig.savefig("images/08_region_state.png")
plt.close('all')

fig, ax = plt.subplots(figsize=(9, 6.2))
loss_mask = state_stats["Profit"] < 0
ax.scatter(state_stats["AvgDiscount"] * 100, state_stats["Margin %"], s=state_stats["Sales"] / 450,
           c=[RED if m else BLUE for m in loss_mask], alpha=.7, edgecolor="white")
for s_name, r in state_stats[loss_mask].iterrows():
    ax.annotate(s_name, (r["AvgDiscount"] * 100, r["Margin %"]), xytext=(6, 4), textcoords="offset points", fontsize=8)
ax.axhline(0, color="k", lw=.8)
ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0)); ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set(title="States: Average Discount vs Profit Margin (red = loss-making)", xlabel="Average discount", ylabel="Profit margin")
fig.savefig("images/09_state_discount_vs_margin.png")
plt.close('all')

heat = df.pivot_table(index="Category", columns="Region", values=["Profit", "Sales"], aggfunc="sum")
margin_heat = heat["Profit"] / heat["Sales"] * 100
lim = margin_heat.abs().max().max()
fig, ax = plt.subplots(figsize=(7.5, 3.8))
im = ax.imshow(margin_heat.values, cmap="RdYlGn", vmin=-lim, vmax=lim, aspect="auto")
ax.set_xticks(range(len(margin_heat.columns))); ax.set_xticklabels(margin_heat.columns)
ax.set_yticks(range(len(margin_heat.index))); ax.set_yticklabels(margin_heat.index); ax.grid(False)
for i in range(margin_heat.shape[0]):
    for j in range(margin_heat.shape[1]):
        ax.text(j, i, f"{margin_heat.iloc[i, j]:.1f}%", ha="center", va="center", fontsize=10, fontweight="bold")
ax.set_title("Profit Margin: Category by Region"); fig.colorbar(im, label="Margin %")
fig.savefig("images/10_category_region_heatmap.png")
plt.close('all')

loss_states = state_stats[loss_mask]
disc_loss_states = df[df["State"].isin(loss_states.index)]["Discount"].mean() * 100
disc_other = df[~df["State"].isin(loss_states.index)]["Discount"].mean() * 100
worst_reg, best_reg = reg["Margin %"].idxmin(), reg["Margin %"].idxmax()
print(f"Takeaway: {best_reg} has the best margin ({reg.loc[best_reg, 'Margin %']:.1f}%), {worst_reg} the weakest "
      f"({reg.loc[worst_reg, 'Margin %']:.1f}%). {len(loss_states)} states lose money overall and they discount "
      f"{disc_loss_states:.0f}% on average vs {disc_other:.0f}% elsewhere.")
reg.round(1)

seg = df.groupby("Segment").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
seg["Margin %"] = seg["Profit"] / seg["Sales"] * 100
fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(seg)); w = .38
b1 = ax.bar(x - w/2, seg["Sales"], w, color=BLUE, label="Sales")
b2 = ax.bar(x + w/2, seg["Profit"], w, color=GREEN, label="Profit")
for i, m in enumerate(seg["Margin %"]):
    ax.text(i, seg["Sales"].iloc[i] * 1.03, f"margin {m:.1f}%", ha="center", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(seg.index); ax.yaxis.set_major_formatter(USD); ax.legend()
ax.set(title="Customer Segment: Sales and Profit")
fig.savefig("images/11_customer_segments.png")
plt.close('all')

cust = df.groupby("Customer ID").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"),
                                     Orders=("Order ID", "nunique"), LastOrder=("Order Date", "max"))
snapshot = df["Order Date"].max() + pd.Timedelta(days=1)
cust["Recency"] = (snapshot - cust["LastOrder"]).dt.days
cust["R"] = pd.qcut(cust["Recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
cust["F"] = pd.qcut(cust["Orders"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
cust["M"] = pd.qcut(cust["Sales"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
cust["RFM Group"] = np.select(
    [(cust.R >= 4) & (cust.F >= 4), (cust.F >= 4) & (cust.R >= 3), (cust.R >= 4), (cust.R <= 2) & (cust.F >= 3)],
    ["Champions", "Loyal", "Recent / Potential", "At Risk"], default="Needs Attention")
rfm = cust.groupby("RFM Group").agg(Customers=("Sales", "size"), Sales=("Sales", "sum"), Profit=("Profit", "sum"))
rfm["% of customers"] = rfm["Customers"] / rfm["Customers"].sum() * 100
rfm["% of sales"] = rfm["Sales"] / rfm["Sales"].sum() * 100
rfm = rfm.sort_values("% of sales", ascending=False)

fig, ax = plt.subplots(figsize=(9, 4.5))
x = np.arange(len(rfm)); w = .38
ax.bar(x - w/2, rfm["% of customers"], w, color=GREY, label="% of customers")
ax.bar(x + w/2, rfm["% of sales"], w, color=BLUE, label="% of sales")
ax.set_xticks(x); ax.set_xticklabels(rfm.index); ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0)); ax.legend()
ax.set(title="RFM Customer Groups: Share of Customers vs Share of Sales")
fig.savefig("images/12_rfm_segments.png")
plt.close('all')

def pareto_curve(series):
    s = series.sort_values(ascending=False)
    return np.arange(1, len(s) + 1) / len(s) * 100, (s.cumsum() / s.sum() * 100).values

cust_sales = df.groupby("Customer ID")["Sales"].sum()
prod_sales = df.groupby("Product ID")["Sales"].sum()
fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
for ax, series, name in [(axes[0], cust_sales, "Customers"), (axes[1], prod_sales, "Products")]:
    xs, ys = pareto_curve(series)
    ax.plot(xs, ys, color=BLUE, lw=2.5)
    ax.axvline(20, color=GREY, ls="--", lw=1)
    at20 = ys[int(len(ys) * .2) - 1]
    ax.annotate(f"Top 20% of {name.lower()}\n= {at20:.0f}% of sales", (20, at20), xytext=(32, at20 - 25),
                arrowprops=dict(arrowstyle="->", color=GREY))
    ax.set(title=f"Revenue Concentration: {name}", xlabel=f"% of {name.lower()} (ranked by sales)", ylabel="Cumulative % of sales")
fig.savefig("images/13_pareto.png")
plt.close('all')

top20_cust = pareto_curve(cust_sales)[1][int(len(cust_sales) * .2) - 1]
top20_prod = pareto_curve(prod_sales)[1][int(len(prod_sales) * .2) - 1]
champ = rfm.loc["Champions"] if "Champions" in rfm.index else None
print(f"Takeaway: the top 20% of customers bring {top20_cust:.0f}% of sales, and the top 20% of products {top20_prod:.0f}%: "
      f"revenue is spread widely, so retention of the many matters more than a few whales. "
      + (f"Champions are {champ['% of customers']:.0f}% of customers but {champ['% of sales']:.0f}% of sales." if champ is not None else ""))
rfm.round(1)

prod = df.groupby("Product Name").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Profit")
short = lambda s: s if len(s) <= 40 else s[:37] + "..."
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
b10, t10 = prod.head(10), prod.tail(10)
axes[0].barh([short(i) for i in b10.index], b10["Profit"], color=RED)
axes[0].set_title("10 Biggest Loss-Making Products"); axes[0].xaxis.set_major_formatter(USD)
axes[1].barh([short(i) for i in t10.index], t10["Profit"], color=GREEN)
axes[1].set_title("10 Most Profitable Products"); axes[1].xaxis.set_major_formatter(USD)
fig.savefig("images/14_top_bottom_products.png")
plt.close('all')
n_loss_prod = (prod["Profit"] < 0).sum()
print(f"Takeaway: {n_loss_prod} of {len(prod)} products ({n_loss_prod / len(prod) * 100:.0f}%) lose money overall; "
      f"the 10 worst lose {money(abs(b10['Profit'].sum()))} while the 10 best earn {money(t10['Profit'].sum())}.")

ship = df.groupby("Ship Mode").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDays=("Ship Days", "mean"))
ship["Margin %"] = ship["Profit"] / ship["Sales"] * 100
ship["Sales share %"] = ship["Sales"] / ship["Sales"].sum() * 100
ship = ship.sort_values("AvgDays")
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
for ax, col, title, fmt in [(axes[0], "Sales share %", "Share of Sales by Ship Mode", "{:.0f}%"),
                            (axes[1], "AvgDays", "Average Delivery Time (days)", "{:.1f}"),
                            (axes[2], "Margin %", "Profit Margin by Ship Mode", "{:.1f}%")]:
    b = ax.bar(ship.index, ship[col], color=BLUE)
    ax.bar_label(b, labels=[fmt.format(v) for v in ship[col]], padding=2, fontsize=9)
    ax.set_title(title); ax.tick_params(axis="x", labelsize=8)
fig.savefig("images/15_shipping.png")
plt.close('all')
print(f"Takeaway: Standard Class carries {ship.loc['Standard Class', 'Sales share %']:.0f}% of sales. Margins are similar across "
      f"ship modes ({ship['Margin %'].min():.1f}% to {ship['Margin %'].max():.1f}%), so shipping speed is not a profit problem. "
      f"Average delivery takes {df['Ship Days'].mean():.1f} days.")
ship.round(1)

corr = df[["Sales", "Quantity", "Discount", "Profit", "Ship Days"]].corr()
fig, ax = plt.subplots(figsize=(5.8, 4.8))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr))); ax.set_xticklabels(corr.columns, rotation=40, ha="right")
ax.set_yticks(range(len(corr))); ax.set_yticklabels(corr.columns); ax.grid(False)
for i in range(len(corr)):
    for j in range(len(corr)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=9)
ax.set_title("Correlation Matrix"); fig.colorbar(im)
fig.savefig("images/16_correlation.png")
plt.close('all')
print(f"Takeaway: discount and profit are negatively correlated ({corr.loc['Discount', 'Profit']:.2f}); "
      f"sales and profit move together ({corr.loc['Sales', 'Profit']:.2f}). Correlation is linear, so the band-level "
      f"analysis above shows the real threshold effect better.")

CAP = 0.20
hi_mask = df["Discount"] > CAP
list_sales = df["Sales"] / (1 - df["Discount"])
capped_sales = list_sales * (1 - CAP)
base_profit, base_sales = df["Profit"].sum(), df["Sales"].sum()
keep_profit, keep_sales = df.loc[~hi_mask, "Profit"].sum(), df.loc[~hi_mask, "Sales"].sum()
rows = []
for kept in [1.0, .75, .5, .25, 0.0]:
    new_profit = keep_profit + kept * (capped_sales - df["Cost"])[hi_mask].sum()
    new_sales = keep_sales + kept * capped_sales[hi_mask].sum()
    rows.append({"Demand retained": f"{kept:.0%}", "Projected profit": new_profit,
                 "Uplift vs today": new_profit - base_profit, "Projected margin %": new_profit / new_sales * 100})
scenario = pd.DataFrame(rows)

fig, ax = plt.subplots(figsize=(9.5, 4.6))
labels = ["Today"] + [f"Cap 20%\n{r} retained" for r in scenario["Demand retained"]]
values = [base_profit] + list(scenario["Projected profit"])
bars = ax.bar(labels, values, color=[GREY] + [GREEN] * len(scenario))
ax.bar_label(bars, labels=[usd(v) for v in values], padding=3)
ax.yaxis.set_major_formatter(USD); ax.set_ylim(0, max(values) * 1.15)
ax.set(title="Projected Total Profit if Discounts Were Capped at 20%", ylabel="Total profit")
ax.tick_params(axis="x", labelsize=8)
fig.savefig("images/17_discount_cap_scenario.png")
plt.close('all')
worst_case = scenario.iloc[-1]
mid_case = scenario[scenario["Demand retained"] == "50%"].iloc[0]
print(f"Takeaway: even if we lose ALL demand on those lines, profit rises by {money(worst_case['Uplift vs today'])} "
      f"(because they lose money), and with 50% retained it rises by {money(mid_case['Uplift vs today'])}, "
      f"lifting margin from {overall_margin:.1f}% to {mid_case['Projected margin %']:.1f}%.")
scenario.round(1)

fig = plt.figure(figsize=(15, 9.5))
gs = fig.add_gridspec(3, 6, height_ratios=[.55, 2, 2], hspace=.55, wspace=.55)
for i, (label, value) in enumerate(kpis):
    ax = fig.add_subplot(gs[0, i]); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="#f4f7fb", ec="#d0d7e2"))
    ax.text(.5, .6, value, ha="center", va="center", fontsize=17, fontweight="bold", color=BLUE, transform=ax.transAxes)
    ax.text(.5, .18, label, ha="center", va="center", fontsize=9, color=GREY, transform=ax.transAxes)
ax = fig.add_subplot(gs[1, :3])
ax.plot(monthly.index, monthly["Sales"], color=BLUE, alpha=.35); ax.plot(monthly.index, monthly["Sales (3M avg)"], color=BLUE, lw=2.5)
ax.plot(monthly.index, monthly["Profit"], color=GREEN, lw=2); ax.yaxis.set_major_formatter(USD); ax.set_title("Sales (blue) and Profit (green) by Month")
ax = fig.add_subplot(gs[1, 3:])
sp = sub.sort_values("Profit")
ax.barh(sp["Sub-Category"], sp["Profit"], color=[RED if v < 0 else GREEN for v in sp["Profit"]]); ax.xaxis.set_major_formatter(USD)
ax.set_title("Profit by Sub-Category"); ax.tick_params(axis="y", labelsize=7)
ax = fig.add_subplot(gs[2, :2])
ax.bar(bands.index.astype(str), bands["AvgProfit"], color=[RED if v < 0 else GREEN for v in bands["AvgProfit"]]); ax.axhline(0, color="k", lw=.8)
ax.yaxis.set_major_formatter(USD); ax.set_title("Avg Profit per Line by Discount")
ax = fig.add_subplot(gs[2, 2:4])
rs = reg.sort_values("Margin %")
ax.bar(rs.index, rs["Margin %"], color=[RED if v < overall_margin else GREEN for v in rs["Margin %"]])
ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0)); ax.set_title("Margin by Region")
ax = fig.add_subplot(gs[2, 4:])
ax.bar(yearly.index.astype(str), yearly["Sales"], color=BLUE); ax.yaxis.set_major_formatter(USD); ax.set_title("Sales by Year")
fig.suptitle("Superstore Executive Dashboard", fontsize=16, fontweight="bold", y=.97)
fig.savefig("images/18_dashboard.png")
plt.close('all')

FINDINGS_TOP3 = top3_names
loser_txt = ", ".join(f"{r['Sub-Category']} ({money(r['Profit'])})" for _, r in losers.iterrows())
tables_disc = sub_disc.loc["Tables", "AvgDiscount"] * 100 if "Tables" in sub_disc.index else float("nan")
worst_states = st.head(3)
uplift_mid = mid_case["Uplift vs today"]
hi_total_loss = hi["Profit"].sum()
hi_share_lines = len(hi) / len(df) * 100

report = f"""# Business Insight Report: Superstore Sales

**Scope:** {len(df):,} order lines, {df['Order Date'].min():%b %Y} to {df['Order Date'].max():%b %Y}, {n_customers:,} customers, {n_orders:,} orders.
**Totals:** {money(total_sales)} sales, {money(total_profit)} profit, {overall_margin:.1f}% margin.
**Tools:** Python, Pandas, Matplotlib. Currency: US dollars.

## Executive summary
- The business grew sales **{cagr:.1f}% a year** ({y0} to {y1}) but margin stayed flat at about {overall_margin:.0f}%, so growth is not becoming more profitable.
- The biggest profit leak is **discounting above 20%**: {hi_share_lines:.0f}% of order lines, but they lose {money(abs(hi_total_loss))} in total and are loss-making {hi_loss:.0f}% of the time.
- Capping discounts at 20% could add roughly **{money(uplift_mid)}** of profit even if half of that demand were lost (see scenario).
- {loser_txt} lose money overall and Furniture earns only {cat.loc['Furniture', 'Margin %']:.1f}% margin.
- {top3_names} generate {top3_share:.0f}% of sales, and {worst_reg} is the weakest region ({reg.loc[worst_reg, 'Margin %']:.1f}% margin).

## Finding 1: Sales grow every year, margin does not
**Observation:** Sales were {money(yearly.loc[y0, 'Sales'])} in {y0} and {money(yearly.loc[y1, 'Sales'])} in {y1} ({cagr:.1f}% a year). Margin moved only between {yearly['Margin %'].min():.1f}% and {yearly['Margin %'].max():.1f}%.
**Evidence:** `images/01_monthly_trend.png`, `images/02_yearly_growth.png`
**Recommendation:** Add profit margin next to revenue in every monthly review, and set a margin floor per category so extra sales are not bought with extra discounts.

## Finding 2: Discounts above 20% destroy profit
**Observation:** Order lines discounted above 20% lose money {hi_loss:.1f}% of the time with a {hi_margin:.1f}% margin. Lines at 20% or below lose money {lo_loss:.1f}% of the time with a {lo_margin:.1f}% margin. Together the deep-discount lines lose {money(abs(hi_total_loss))}.
**Evidence:** `images/06_discount_impact.png`, `images/17_discount_cap_scenario.png`
**Recommendation:** Cap discounts at 20% unless a manager approves. In the scenario, profit rises by {money(uplift_mid)} with 50% demand retained and still rises by {money(worst_case['Uplift vs today'])} if all of that demand is lost. Test bundles or free shipping instead of price cuts.

## Finding 3: Tables, Bookcases and Supplies lose money, and Furniture margin is thin
**Observation:** {loser_txt} lose money overall. Tables are discounted {tables_disc:.0f}% on average. Furniture earns {cat.loc['Furniture', 'Margin %']:.1f}% margin versus {cat.loc['Technology', 'Margin %']:.1f}% for Technology and {cat.loc['Office Supplies', 'Margin %']:.1f}% for Office Supplies. {top_sub['Sub-Category']} is the best sub-category at {money(top_sub['Profit'])}.
**Evidence:** `images/04_subcategory_profit.png`, `images/05_sales_vs_margin.png`, `images/07_discount_by_subcategory.png`
**Recommendation:** Reprice or reduce discounts on Tables and Bookcases first, review supplier costs for Supplies, and shift promotion budget toward Technology and Office Supplies.

## Finding 4: Central region and a group of states lose money through heavy discounting
**Observation:** {best_reg} has the best margin ({reg.loc[best_reg, 'Margin %']:.1f}%) and {worst_reg} the weakest ({reg.loc[worst_reg, 'Margin %']:.1f}%). {len(loss_states)} states lose money overall; the worst are {', '.join(f'{i} ({money(v)})' for i, v in worst_states.items())}. Loss-making states discount {disc_loss_states:.0f}% on average versus {disc_other:.0f}% elsewhere.
**Evidence:** `images/08_region_state.png`, `images/09_state_discount_vs_margin.png`, `images/10_category_region_heatmap.png`
**Recommendation:** Set state-level discount limits starting with the three worst states, and copy the pricing practice of the {best_reg} region.

## Finding 5: Sales are seasonal and customer value is spread widely
**Observation:** {top3_names} generate {top3_share:.1f}% of annual sales (an even spread would be 25%). The top 20% of customers bring {top20_cust:.0f}% of sales, so revenue is not dependent on a few accounts; {rfm.loc['At Risk', 'Customers'] if 'At Risk' in rfm.index else 0:.0f} customers are in the At Risk RFM group.
**Evidence:** `images/03_seasonality.png`, `images/12_rfm_segments.png`, `images/13_pareto.png`
**Recommendation:** Build stock and staffing ahead of the peak months, run planned promotions in the slow months, and launch a win-back campaign for At Risk customers.

## Supporting analysis
- Customer segments: `images/11_customer_segments.png`; best and worst products: `images/14_top_bottom_products.png`; shipping: `images/15_shipping.png`; correlation: `images/16_correlation.png`; dashboard: `images/18_dashboard.png`.
- Average delivery time is {df['Ship Days'].mean():.1f} days and margin is similar across ship modes, so shipping is not a profit driver.
- {n_loss_prod} of {len(prod)} products lose money overall.

## Method and limitations
- Cleaning: removed duplicates (none found), parsed dates, trimmed text, added Year, Month, Ship Days, Cost, Margin and Discount Band. Outliers were kept as real transactions.
- The scenario assumes unit cost stays fixed and models demand retention in steps; it is an estimate, not a forecast.
- Data covers one retailer over four years and shows correlation, not proof of cause: for example, heavy discounts may also be applied to products that were already struggling.
- Amounts are US dollars; there is no cost or inventory data beyond profit, so margin analysis is at the order-line level.
"""
with open("report/insights.md", "w", encoding="utf-8") as f:
    f.write(report)
print(report)
