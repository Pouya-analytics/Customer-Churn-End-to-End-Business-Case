# -*- coding: utf-8 -*-
"""
roi_analysis.py
------------------
Translates the churn driver analysis into a financial business case:
what does churn currently cost, and what's the expected ROI of a
targeted retention intervention aimed at the highest-risk segment
identified in driver_analysis.py (month-to-month customers without
tech support / online security)?

All financial assumptions are stated explicitly as assumptions, not
disguised as findings -- this is a worked illustrative business case,
not a claim about a real company's real finances.
"""
import os
import sys
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_data import load_and_clean

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------
# ASSUMPTIONS -- stated explicitly, used consistently throughout.
# These are illustrative, reasonable SaaS/subscription-business
# assumptions, not pulled from this specific (real) dataset's company,
# since the dataset itself doesn't disclose intervention costs or
# retention-program effectiveness -- that information doesn't exist in
# any public churn dataset, for the obvious reason that it depends on
# a specific company's specific program.
# ---------------------------------------------------------------------
RETENTION_OFFER_COST_PER_CUSTOMER = 50    # e.g. a discount, account-manager outreach cost
RETENTION_OFFER_SUCCESS_RATE = 0.30        # assumed % of contacted at-risk customers who don't churn as a result
ANALYSIS_HORIZON_MONTHS = 12                # how many months of retained revenue we credit the intervention with


def main():
    df = load_and_clean()

    print("=" * 75)
    print("CURRENT-STATE FINANCIAL IMPACT OF CHURN")
    print("=" * 75)

    total_customers = len(df)
    churned = df[df["churned"] == 1]
    retained = df[df["churned"] == 0]

    monthly_revenue_lost_to_churn = churned["MonthlyCharges"].sum()
    avg_monthly_charge_churned = churned["MonthlyCharges"].mean()
    avg_monthly_charge_retained = retained["MonthlyCharges"].mean()

    print(f"\nTotal customers in dataset: {total_customers:,}")
    print(f"Churned customers: {len(churned):,} ({len(churned)/total_customers*100:.1f}%)")
    print(f"Avg monthly charge, churned customers:  ${avg_monthly_charge_churned:.2f}")
    print(f"Avg monthly charge, retained customers: ${avg_monthly_charge_retained:.2f}")
    print(f"\nTotal monthly recurring revenue LOST to churned customers: ${monthly_revenue_lost_to_churn:,.2f}")
    print(f"Annualized: ${monthly_revenue_lost_to_churn * 12:,.2f}")
    print(f"\n(Note: this is revenue associated with customers who DID churn in this dataset --")
    print(f" a snapshot of churn's scale, not a forward-looking forecast of next year's losses,")
    print(f" since this dataset is a single historical snapshot, not a time series.)")

    # -------------------------------------------------------------
    # TARGET SEGMENT: the highest-leverage group identified in
    # driver_analysis.py -- month-to-month contract customers without
    # tech support or online security, since that combination showed
    # the largest churn-rate spread of any single driver.
    # -------------------------------------------------------------
    print("\n" + "=" * 75)
    print("TARGET SEGMENT FOR RETENTION INTERVENTION")
    print("=" * 75)

    target_segment = df[
        (df["Contract"] == "Month-to-month") &
        (df["TechSupport"] != "Yes") &
        (df["OnlineSecurity"] != "Yes")
    ]
    target_churned = target_segment[target_segment["churned"] == 1]
    target_active = target_segment[target_segment["churned"] == 0]

    print(f"\nSegment definition: Month-to-month contract AND no tech support AND no online security")
    print(f"Segment size: {len(target_segment):,} customers ({len(target_segment)/total_customers*100:.1f}% of base)")
    print(f"Segment churn rate: {target_segment['churned'].mean()*100:.1f}% "
          f"(vs. {df['churned'].mean()*100:.1f}% overall)")
    print(f"Currently-active customers in this segment (the intervention's actual targets): {len(target_active):,}")
    print(f"Avg monthly charge in this segment: ${target_segment['MonthlyCharges'].mean():.2f}")

    # -------------------------------------------------------------
    # ROI CALCULATION
    # -------------------------------------------------------------
    print("\n" + "=" * 75)
    print(f"ROI OF A RETENTION INTERVENTION (illustrative assumptions stated below)")
    print("=" * 75)
    print(f"\nAssumptions (NOT derived from this dataset -- explicitly stated, illustrative):")
    print(f"  Cost per customer contacted:        ${RETENTION_OFFER_COST_PER_CUSTOMER}")
    print(f"  Assumed success rate (avoids churn): {RETENTION_OFFER_SUCCESS_RATE*100:.0f}%")
    print(f"  Revenue credit horizon:              {ANALYSIS_HORIZON_MONTHS} months")

    n_targeted = len(target_active)
    total_cost = n_targeted * RETENTION_OFFER_COST_PER_CUSTOMER
    n_retained_by_program = n_targeted * RETENTION_OFFER_SUCCESS_RATE
    avg_monthly_charge_target = target_active["MonthlyCharges"].mean()
    revenue_saved = n_retained_by_program * avg_monthly_charge_target * ANALYSIS_HORIZON_MONTHS

    roi = (revenue_saved - total_cost) / total_cost
    payback_months = total_cost / (n_retained_by_program * avg_monthly_charge_target)

    print(f"\nCustomers targeted: {n_targeted:,}")
    print(f"Total program cost: ${total_cost:,.2f}")
    print(f"Expected customers retained by the program: {n_retained_by_program:,.1f}")
    print(f"Revenue saved over {ANALYSIS_HORIZON_MONTHS} months: ${revenue_saved:,.2f}")
    print(f"Net benefit: ${revenue_saved - total_cost:,.2f}")
    print(f"ROI: {roi*100:.0f}%")
    print(f"Payback period: {payback_months:.1f} months")

    # -------------------------------------------------------------
    # SENSITIVITY ANALYSIS -- how much does the conclusion depend on
    # the assumed success rate? This is the part that makes an ROI
    # claim defensible rather than a single fragile point estimate.
    # -------------------------------------------------------------
    print("\n" + "-" * 75)
    print("SENSITIVITY: ROI at different assumed success rates")
    print("-" * 75)
    sensitivity_rows = []
    for rate in [0.10, 0.15, 0.20, 0.30, 0.40, 0.50]:
        n_ret = n_targeted * rate
        rev = n_ret * avg_monthly_charge_target * ANALYSIS_HORIZON_MONTHS
        roi_s = (rev - total_cost) / total_cost
        sensitivity_rows.append({"success_rate": rate, "roi_pct": roi_s * 100,
                                  "net_benefit": rev - total_cost})
        print(f"  success_rate={rate*100:4.0f}%  ->  ROI={roi_s*100:6.0f}%  "
              f"net_benefit=${rev - total_cost:,.0f}")

    breakeven_rate = total_cost / (n_targeted * avg_monthly_charge_target * ANALYSIS_HORIZON_MONTHS)
    print(f"\nBreak-even success rate (ROI=0%): {breakeven_rate*100:.1f}%")
    print(f"(i.e. the program is profitable as long as more than "
          f"{breakeven_rate*100:.1f}% of targeted customers are retained)")

    pd.DataFrame(sensitivity_rows).to_csv(os.path.join(OUTPUT_DIR, "roi_sensitivity.csv"), index=False)

    summary = pd.DataFrame([{
        "segment_size": len(target_segment), "segment_active_customers": n_targeted,
        "segment_churn_rate": target_segment["churned"].mean(),
        "overall_churn_rate": df["churned"].mean(),
        "program_cost": total_cost, "expected_retained": n_retained_by_program,
        "revenue_saved_12mo": revenue_saved, "net_benefit_12mo": revenue_saved - total_cost,
        "roi_pct": roi * 100, "payback_months": payback_months,
        "breakeven_success_rate_pct": breakeven_rate * 100,
    }])
    summary.to_csv(os.path.join(OUTPUT_DIR, "roi_summary.csv"), index=False)
    print(f"\nResults saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
