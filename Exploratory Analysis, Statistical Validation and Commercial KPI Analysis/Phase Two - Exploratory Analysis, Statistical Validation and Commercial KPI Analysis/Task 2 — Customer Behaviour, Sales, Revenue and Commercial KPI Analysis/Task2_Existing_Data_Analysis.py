# Task Two — source-level analysis and validation diagnostics
# This script intentionally does not invent missing KPI formulas or join incompatible customer datasets.
import pandas as pd
from pathlib import Path

BASE = Path("/mnt/data")
sources = {
    "sales": BASE / "Sales_Transaction_Cleaned(2).csv",
    "daily_kpi": BASE / "Revenue_KPI_Daily.csv",
    "sales_performance": BASE / "Sales_Performance_Workbook.xlsx",
    "revenue_decomposition": BASE / "Revenue_Trend_Decomposition.xlsx",
    "channel_comparison": BASE / "Channel_Performance_Compare.xlsx",
    "behaviour_events": BASE / "phase_one_inputs/Customer_Behaviour_Events.csv",
    "conversion_funnel": BASE / "Conversion_Funnel_Analysis.xlsx",
    "dashboard_adoption": BASE / "Dashboard_Adoption_Metrics.xlsx",
    "operational_scorecard": BASE / "Operational_KPI_Scorecard.xlsx",
    "kpi_catalogue": BASE / "KPI_Definition_Catalogue.csv",
    "assumption_log": BASE / "Assumption_and_Method_Log.csv",
    "dashboard_facts": BASE / "Dashboard_Source_Facts.csv",
    "stakeholder_tracker": BASE / "Stakeholder_Report_Tracker.csv",
}
def load(path):
    return pd.read_csv(path) if path.suffix.lower() == ".csv" else pd.read_excel(path)
data = {name: load(path) for name, path in sources.items()}

sales = data["sales"]
candidate_revenue = sales["quantity"] * sales["unit_price"] * (1 - sales["discount_pct"] / 100)
print("Revenue formula mismatches:", (candidate_revenue - sales["net_revenue"]).abs().gt(0.02).sum())

sales_perf = data["sales_performance"]
print("Sales workbook reversed periods:",
      (pd.to_datetime(sales_perf.period_start) > pd.to_datetime(sales_perf.period_end)).sum())
print("AOV diagnostic mismatches:",
      (sales_perf.avg_order_value - sales_perf.net_revenue / sales_perf.order_count).abs().gt(0.02).sum())

events = data["behaviour_events"]
print("Event rows:", len(events), "distinct customer IDs:", events.customer_id.nunique())
print("Conversion-flag Yes rows:", events.conversion_flag.eq("Yes").sum())
print("Bounce-flag Yes rows:", events.bounce_flag.eq("Yes").sum())

funnel = data["conversion_funnel"]
print("Funnel reversed periods:",
      (pd.to_datetime(funnel.period_start) > pd.to_datetime(funnel.period_end)).sum())
print("Funnel stage order violations:",
      ((funnel.stage_view < funnel.stage_engage) |
       (funnel.stage_engage < funnel.stage_intent) |
       (funnel.stage_intent < funnel.stage_purchase)).sum())

daily = data["daily_kpi"]
print("Daily KPI achievement arithmetic mismatches:",
      (daily.achievement_pct - daily.actual_value / daily.target_value * 100).abs().gt(0.1).sum())
print("Daily KPI variance mismatches:",
      (daily.variance - (daily.actual_value - daily.target_value)).abs().gt(0.02).sum())

score = data["operational_scorecard"]
print("Scorecard simple achievement diagnostic mismatches:",
      (score.achievement_pct - score.actual / score.target * 100).abs().gt(0.1).sum())

# Keep descriptive summaries at source grain. Do not merge datasets without approved keys and grain.
print("\\nSales by channel (stored revenue is unvalidated):")
print(sales.groupby("channel").agg(
    transactions=("transaction_id", "count"),
    units=("quantity", "sum"),
    stored_revenue_unvalidated=("net_revenue", "sum")
))
