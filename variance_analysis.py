import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os

# ── 1. Generate Dataset ────────────────────────────────────────────────────────

months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

categories = {
    "Marketing":  [5000,5000,5500,5500,6000,6000,6000,6000,5500,5500,7000,8000],
    "Salaries":   [20000]*12,
    "Operations": [8000,8000,8500,8500,9000,9000,9000,9000,8500,8500,9500,10000],
    "IT":         [3000,3000,3500,3000,3000,3500,3000,3000,3500,3000,3000,4000],
    "Travel":     [2000,1500,2500,2000,3000,2500,2000,1500,2500,2000,1500,3000],
    "Training":   [1000,1000,1500,1000,1000,1500,1000,1000,1500,1000,1000,2000],
}

actuals = {
    "Marketing":  [4800,5200,6000,5300,6500,5800,6200,5900,5000,5800,7500,8500],
    "Salaries":   [20000,20000,20500,20000,20000,20500,20000,20000,20500,20000,20000,21000],
    "Operations": [7800,8200,9000,8300,9500,8800,9200,8600,8000,9000,10000,11000],
    "IT":         [2800,3200,3800,2900,3100,3600,2800,3100,3700,3100,3200,4500],
    "Travel":     [1800,1600,2800,2100,3500,2300,2200,1400,2700,2100,1600,3500],
    "Training":   [900,1100,1600,950,1050,1700,900,1100,1650,1000,950,2200],
}

rows = []
for cat in categories:
    for i, month in enumerate(months):
        rows.append({
            "Month": month,
            "Category": cat,
            "Budget": categories[cat][i],
            "Actual": actuals[cat][i]
        })

df = pd.DataFrame(rows)
df["Variance"] = df["Actual"] - df["Budget"]
df["Variance_%"] = ((df["Variance"] / df["Budget"]) * 100).round(2)
df["Status"] = df["Variance"].apply(
    lambda x: "Over Budget" if x > 0 else ("Under Budget" if x < 0 else "On Track")
)

df.to_csv("budget_vs_actual.csv", index=False)
print("✅ Dataset saved: budget_vs_actual.csv")


# ── 2. Summary Report ──────────────────────────────────────────────────────────

summary = df.groupby("Category").agg(
    Total_Budget=("Budget", "sum"),
    Total_Actual=("Actual", "sum"),
    Total_Variance=("Variance", "sum")
).reset_index()
summary["Variance_%"] = ((summary["Total_Variance"] / summary["Total_Budget"]) * 100).round(2)
summary["Status"] = summary["Total_Variance"].apply(
    lambda x: "Over Budget" if x > 0 else "Under Budget"
)

print("\n── Annual Variance Summary by Category ──")
print(summary.to_string(index=False))

over  = summary[summary["Total_Variance"] > 0]["Total_Variance"].sum()
under = summary[summary["Total_Variance"] < 0]["Total_Variance"].sum()
print(f"\nTotal Over Budget:  ${over:,.0f}")
print(f"Total Under Budget: ${under:,.0f}")
print(f"Net Variance:       ${over+under:,.0f}")


# ── 3. Charts ──────────────────────────────────────────────────────────────────

os.makedirs("charts", exist_ok=True)
colors_map = {"Over Budget": "#E05C5C", "Under Budget": "#4CAF82", "On Track": "#888888"}

# Chart 1 — Budget vs Actual by Category (bar chart)
fig, ax = plt.subplots(figsize=(10, 5))
x = range(len(summary))
width = 0.35
bars1 = ax.bar([i - width/2 for i in x], summary["Total_Budget"], width, label="Budget", color="#4A90D9")
bars2 = ax.bar([i + width/2 for i in x], summary["Total_Actual"], width, label="Actual", color="#E05C5C")
ax.set_xticks(list(x))
ax.set_xticklabels(summary["Category"], fontsize=11)
ax.set_ylabel("Amount ($)", fontsize=11)
ax.set_title("Annual Budget vs Actual by Category", fontsize=13, fontweight="bold", pad=15)
ax.legend(fontsize=10)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig("charts/01_budget_vs_actual.png", dpi=150)
plt.close()
print("\n✅ Chart 1 saved")

# Chart 2 — Variance % by Category (horizontal bar)
fig, ax = plt.subplots(figsize=(9, 4))
bar_colors = [colors_map[s] for s in summary["Status"]]
bars = ax.barh(summary["Category"], summary["Variance_%"], color=bar_colors)
ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlabel("Variance (%)", fontsize=11)
ax.set_title("Variance % by Category (Annual)", fontsize=13, fontweight="bold", pad=15)
for bar, val in zip(bars, summary["Variance_%"]):
    ax.text(val + (0.1 if val >= 0 else -0.1), bar.get_y() + bar.get_height()/2,
            f"{val:+.1f}%", va="center", ha="left" if val >= 0 else "right", fontsize=9)
over_patch  = mpatches.Patch(color="#E05C5C", label="Over Budget")
under_patch = mpatches.Patch(color="#4CAF82", label="Under Budget")
ax.legend(handles=[over_patch, under_patch], fontsize=9)
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig("charts/02_variance_percent.png", dpi=150)
plt.close()
print("✅ Chart 2 saved")

# Chart 3 — Monthly Total Budget vs Actual (line chart)
monthly = df.groupby("Month").agg(Budget=("Budget","sum"), Actual=("Actual","sum")).reindex(months)
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(months, monthly["Budget"], marker="o", label="Budget", color="#4A90D9", linewidth=2)
ax.plot(months, monthly["Actual"], marker="o", label="Actual", color="#E05C5C", linewidth=2)
ax.fill_between(months, monthly["Budget"], monthly["Actual"],
                where=monthly["Actual"] > monthly["Budget"],
                alpha=0.15, color="#E05C5C", label="Over Budget area")
ax.fill_between(months, monthly["Budget"], monthly["Actual"],
                where=monthly["Actual"] <= monthly["Budget"],
                alpha=0.15, color="#4CAF82", label="Under Budget area")
ax.set_ylabel("Total Spend ($)", fontsize=11)
ax.set_title("Monthly Budget vs Actual — All Categories", fontsize=13, fontweight="bold", pad=15)
ax.legend(fontsize=9)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig("charts/03_monthly_trend.png", dpi=150)
plt.close()
print("✅ Chart 3 saved")

print("\n✅ All done! Files created:")
print("   budget_vs_actual.csv")
print("   charts/01_budget_vs_actual.png")
print("   charts/02_variance_percent.png")
print("   charts/03_monthly_trend.png")
