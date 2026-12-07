# Activity 4 – Statistical Validation
# Reproducible analysis of the prepared Customer Master dataset.
# Python: pandas, numpy, scipy, statsmodels

from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests

DATA_DIR = Path("Task_Two_SQL_Extraction_Joining_Python_Cleaning")
cm = pd.read_csv(DATA_DIR / "Customer_Master_Prepared_v1.csv")
validation = pd.read_csv("Statistical_Validation_Results.csv")

ALPHA = 0.05
SEED = 20261207

# Test 1: Chi-square association between segment and active status
table = pd.crosstab(cm["segment"], cm["active_flag"])
chi2, p_chi, dof, expected = stats.chi2_contingency(table)
n = table.to_numpy().sum()
cramers_v = np.sqrt(chi2 / (n * min(table.shape[0]-1, table.shape[1]-1)))

# Test 2: Spearman rank correlation between tenure and risk
pair = cm[["tenure_days", "risk_score"]].dropna()
rho, p_spearman = stats.spearmanr(pair["tenure_days"], pair["risk_score"])

# Bootstrap 95% CI for Spearman rho
rng = np.random.default_rng(SEED)
x, y = pair["tenure_days"].to_numpy(), pair["risk_score"].to_numpy()
boot = []
for _ in range(1000):
    idx = rng.integers(0, len(pair), len(pair))
    if np.std(x[idx]) > 0 and np.std(y[idx]) > 0:
        boot.append(stats.spearmanr(x[idx], y[idx]).statistic)
ci_spearman = np.quantile(boot, [0.025, 0.975])

# Test 3: Kruskal-Wallis comparison of risk score across segments
groups = [g["risk_score"].dropna().to_numpy() for _, g in cm.groupby("segment")]
kw = stats.kruskal(*groups)
N = sum(len(g) for g in groups)
k = len(groups)
epsilon_squared = (kw.statistic - k + 1) / (N - k)

# Holm adjustment across the three primary tests
p_adjusted = multipletests([p_chi, p_spearman, kw.pvalue],
                           alpha=ALPHA, method="holm")[1]

print("Chi-square:", chi2, "df:", dof, "p:", p_chi, "Cramer's V:", cramers_v)
print("Minimum expected count:", expected.min())
print("Spearman rho:", rho, "p:", p_spearman, "95% bootstrap CI:", ci_spearman)
print("Kruskal-Wallis H:", kw.statistic, "df:", k-1, "p:", kw.pvalue,
      "epsilon-squared:", epsilon_squared)
print("Holm-adjusted p-values:", p_adjusted)

# Audit supplied validation records – do not assume opaque codes map to this dataset
invalid_p = validation["p_value"].isna() | ~validation["p_value"].between(0, 1)
flag_mismatch = (validation["p_value"] < ALPHA) != validation["significance_flag"].eq("Yes")
reversed_ci = validation["confidence_interval_low"] > validation["confidence_interval_high"]
print("Supplied log rows:", len(validation))
print("Invalid p-values:", int(invalid_p.sum()))
print("Significance flag mismatches:", int(flag_mismatch.sum()))
print("Reversed confidence intervals:", int(reversed_ci.sum()))
