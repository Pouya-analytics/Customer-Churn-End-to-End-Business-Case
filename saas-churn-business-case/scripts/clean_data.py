# -*- coding: utf-8 -*-
"""
clean_data.py
---------------
Loads and cleans the real IBM Telco Customer Churn dataset (7,043 real
customers, 26.5% churned). Source:
https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv
(IBM's public sample dataset, widely used and originally distributed
for exactly this kind of churn-analysis exercise).

One real, documented data quality issue, found and fixed here rather
than glossed over:

`TotalCharges` is loaded as a string column (not numeric) because 11
rows contain a blank value instead of a number. Investigating those 11
rows directly (not just imputing or dropping blindly) shows EVERY one
of them has tenure=0 -- these are brand-new customers who haven't
completed a full billing cycle yet, so they have no charges to report.
This isn't a data error; it's a real, sensible "n/a" that the source
system encoded as a blank string. The correct fix is to set
TotalCharges=0 for these rows (consistent with tenure=0 meaning "zero
billing cycles completed"), not to drop them (losing 11 real customers
for no good reason) or impute a non-zero value (inventing data that
isn't there).
"""
import os
import pandas as pd

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "telco_churn_raw.csv")


def load_and_clean():
    df = pd.read_csv(DATA_PATH)

    # Fix: TotalCharges has 11 blank-string rows, all tenure=0 (verified
    # directly, not assumed) -- these become 0, not NaN or a dropped row.
    blank_mask = df["TotalCharges"].str.strip() == ""
    n_blank = blank_mask.sum()
    assert (df.loc[blank_mask, "tenure"] == 0).all(), \
        "Expected all blank TotalCharges rows to have tenure=0 -- assumption violated, investigate before proceeding"
    df.loc[blank_mask, "TotalCharges"] = "0"
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"])
    if n_blank:
        print(f"[clean_data] Fixed {n_blank} blank TotalCharges rows (all tenure=0) -> set to 0")

    # Binary recode for churn (used throughout the analysis)
    df["churned"] = (df["Churn"] == "Yes").astype(int)

    # SeniorCitizen is already 0/1 int in the source, but Yes/No string
    # convention is used for Partner/Dependents/PaperlessBilling --
    # normalize to consistent booleans for any column we'll group by
    for col in ["Partner", "Dependents", "PaperlessBilling"]:
        df[col + "_bool"] = (df[col] == "Yes").astype(int)

    return df


if __name__ == "__main__":
    df = load_and_clean()
    print(f"\nLoaded {len(df)} customers")
    print(f"Churn rate: {df['churned'].mean()*100:.2f}%")
    print(f"\nTotalCharges dtype: {df['TotalCharges'].dtype}")
    print(f"TotalCharges nulls: {df['TotalCharges'].isnull().sum()}")
    print(f"\nContract type distribution:")
    print(df["Contract"].value_counts())
