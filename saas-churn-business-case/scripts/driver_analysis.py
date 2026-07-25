# -*- coding: utf-8 -*-
"""
driver_analysis.py
---------------------
Identifies which factors most strongly associate with churn, using
chi-square tests for categorical drivers and point-biserial correlation
for continuous ones -- the same rigor (real statistical tests, not just
eyeballing a bar chart) as the earlier statistics-focused projects in
this portfolio, applied here in service of a business question rather
than as the main deliverable.
"""
import os
import pandas as pd
import numpy as np
from scipy import stats

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_data import load_and_clean

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

CATEGORICAL_DRIVERS = [
    "Contract", "InternetService", "PaymentMethod", "OnlineSecurity",
    "TechSupport", "PaperlessBilling", "SeniorCitizen", "Partner", "Dependents",
]
CONTINUOUS_DRIVERS = ["tenure", "MonthlyCharges", "TotalCharges"]


def categorical_driver_test(df, col):
    """Chi-square test of independence between a categorical driver and
    churn, plus the churn rate per category (the business-readable
    output a stakeholder actually wants alongside the p-value)."""
    contingency = pd.crosstab(df[col], df["churned"])
    chi2, p, dof, _ = stats.chi2_contingency(contingency)
    churn_rate_by_category = df.groupby(col)["churned"].mean().sort_values(ascending=False)
    return chi2, p, churn_rate_by_category


def continuous_driver_test(df, col):
    """Point-biserial correlation between a continuous driver and the
    binary churn outcome -- mathematically a Pearson correlation
    against a 0/1 variable, with a clear, standard interpretation."""
    corr, p = stats.pointbiserialr(df["churned"], df[col])
    return corr, p


def main():
    df = load_and_clean()

    print("=" * 75)
    print("CHURN DRIVER ANALYSIS")
    print("=" * 75)
    print(f"\nOverall churn rate: {df['churned'].mean()*100:.2f}% ({df['churned'].sum()} of {len(df)} customers)")

    print("\n" + "-" * 75)
    print("CATEGORICAL DRIVERS (chi-square test of independence)")
    print("-" * 75)
    categorical_results = []
    for col in CATEGORICAL_DRIVERS:
        chi2, p, churn_rates = categorical_driver_test(df, col)
        categorical_results.append({"driver": col, "chi2": chi2, "p_value": p,
                                     "max_churn_rate": churn_rates.max(),
                                     "min_churn_rate": churn_rates.min(),
                                     "spread": churn_rates.max() - churn_rates.min()})
        print(f"\n{col}: chi2={chi2:.2f}, p={p:.2e}")
        print(churn_rates.apply(lambda x: f"{x*100:.1f}%").to_string())

    cat_results_df = pd.DataFrame(categorical_results).sort_values("spread", ascending=False)
    cat_results_df.to_csv(os.path.join(OUTPUT_DIR, "categorical_driver_results.csv"), index=False)

    print("\n" + "-" * 75)
    print("CONTINUOUS DRIVERS (point-biserial correlation with churn)")
    print("-" * 75)
    continuous_results = []
    for col in CONTINUOUS_DRIVERS:
        corr, p = continuous_driver_test(df, col)
        continuous_results.append({"driver": col, "correlation": corr, "p_value": p})
        print(f"{col:20s}: r={corr:+.3f}, p={p:.2e}")

    cont_results_df = pd.DataFrame(continuous_results)
    cont_results_df.to_csv(os.path.join(OUTPUT_DIR, "continuous_driver_results.csv"), index=False)

    print("\n" + "=" * 75)
    print("RANKED DRIVERS BY CHURN-RATE SPREAD (categorical)")
    print("=" * 75)
    print(cat_results_df[["driver", "p_value", "min_churn_rate", "max_churn_rate", "spread"]]
          .assign(min_churn_rate=lambda d: (d["min_churn_rate"]*100).round(1),
                  max_churn_rate=lambda d: (d["max_churn_rate"]*100).round(1),
                  spread=lambda d: (d["spread"]*100).round(1))
          .to_string(index=False))


if __name__ == "__main__":
    main()
