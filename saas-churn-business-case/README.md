# Customer Churn: End-to-End Business Case for a Retention Program

A complete business analysis — from a vague business question to a
stakeholder-ready recommendation with a quantified ROI — on a real
dataset of 7,043 subscription customers. This is the capstone project
of this portfolio: where Projects 1–9 each demonstrate one technical
skill in depth, this one demonstrates the thing a freelance client or
employer actually pays for — turning data into a decision.

## The business question

*"Should we invest in a customer retention program, and if so, who
should we target and what return should we expect?"*

This is the question every other project in this portfolio implicitly
serves but rarely states outright. This project starts here and works
backward to the analysis needed to answer it, rather than starting from
a dataset and looking for something interesting to say about it.

## About the data

**Real data.** Source: the IBM Telco Customer Churn dataset, 7,043
real (anonymized) subscription customer accounts, 26.5% churned —
[a widely used public dataset originally distributed by IBM](https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv)
for exactly this kind of churn-analysis exercise. No synthetic
disclosure needed.

**One real, documented data quality issue, found and fixed rather than
hidden:** `TotalCharges` loads as a string column because 11 rows have
a blank value instead of a number. Investigating those 11 rows
directly (not assuming and not blindly imputing) shows every one of
them has `tenure=0` — brand-new customers who haven't completed a
billing cycle yet, so they have nothing to report. The fix sets
`TotalCharges=0` for these rows, consistent with what `tenure=0`
actually means, rather than dropping 11 real customers or inventing a
non-zero value. See `clean_data.py` for the verified fix.

## The four-stage analysis

### 1. Clean (`clean_data.py`)
Load and fix the data quality issue above. Verified: 0 nulls after
cleaning, 26.54% churn rate (matches this dataset's well-documented
public figure).

### 2. Find the drivers (`driver_analysis.py`)
Every categorical driver tested with a chi-square test of independence
(not eyeballed from a bar chart); continuous drivers tested with
point-biserial correlation. All listed drivers are significant at
p<0.001 — ranked here by effect size (churn-rate spread), not just
statistical significance, since with n=7,043 almost everything is
"significant" and spread is what actually matters for prioritization.

| Driver | Lowest-churn category | Highest-churn category | Spread |
|---|---|---|---|
| **Contract type** | Two-year: 2.8% | Month-to-month: 42.7% | **39.9 pts** |
| Internet service | None: 7.4% | Fiber optic: 41.9% | 34.5 pts |
| Online security | Has it: 14.6% | No internet/none: 41.8% | 34.4 pts |
| Tech support | Has it: 15.2% | No internet/none: 41.6% | 34.2 pts |
| Payment method | Credit card (auto): 15.2% | Electronic check: 45.3% | 30.0 pts |

Contract type alone is a **15x** difference in churn rate between the
best and worst category — the single highest-leverage lever in the
entire dataset.

### 3. Quantify the stakes (`roi_analysis.py`)
- Current annualized revenue lost to churn: **$1,669,570**
- Target segment identified (month-to-month + no tech support + no
  online security): **47.8% churn rate** vs. 26.5% overall, 1,405
  currently-active customers
- Illustrative retention program (assumptions stated explicitly, see
  script): **295% ROI**, 3.0-month payback, at a 30% assumed success
  rate
- **Break-even success rate: 7.6%** — the program is profitable even
  if it's roughly 4x less effective than the central assumption, which
  is what makes this a *robust* recommendation, not a fragile one that
  only works if everything goes optimally

![Business case dashboard](output/business_case_dashboard.png)

### 4. Communicate it (`output/executive_summary.docx`)
A 3-page Word document — the actual stakeholder-facing deliverable.
Not a notebook, not a slide deck of raw charts: an executive summary,
a driver table, the ROI case with sensitivity, the supporting charts,
and an explicit "Caveats and Next Steps" section that states the
association-vs-causation limitation plainly rather than overselling
the recommendation's certainty.

**This is the file to open if you only open one thing in this repo.**

## Why this project ends the way it does

The README — and the executive summary itself — end with a caveats
section, not a triumphant conclusion. Three things are stated
explicitly:

1. This is a historical snapshot, not a forecast — the $1.67M figure
   describes the scale of past churn, not a prediction of next year's.
2. The program's cost and success-rate assumptions are illustrative;
   no public churn dataset contains real intervention-cost data,
   because that depends on a specific company's specific program. A
   real deployment should pilot on 100–200 customers to measure the
   actual rate before committing budget.
3. **The driver analysis is associational, not causal.** Customers
   without tech support churn more — that doesn't establish that
   *adding* tech support, by itself, would reduce a given customer's
   risk. The recommendation targets a high-risk segment; it does not
   claim to have identified and fixed the mechanism causing that risk.

A business case that hides its own limitations is a worse business
case, not a more persuasive one — a stakeholder who later discovers an
unstated assumption trusts the next analysis less.

## Repo structure

```
.
├── data/
│   └── telco_churn_raw.csv          # real IBM Telco churn dataset
├── scripts/
│   ├── clean_data.py                 # loads + fixes the TotalCharges issue
│   ├── driver_analysis.py            # chi-square / point-biserial driver tests
│   └── roi_analysis.py               # financial quantification + sensitivity
├── output/
│   ├── categorical_driver_results.csv
│   ├── continuous_driver_results.csv
│   ├── roi_sensitivity.csv
│   ├── roi_summary.csv
│   ├── business_case_dashboard.png
│   └── executive_summary.docx        # <-- the actual deliverable
└── requirements.txt
```

## How to run it

```bash
pip install -r requirements.txt
python scripts/clean_data.py        # verify the data cleaning
python scripts/driver_analysis.py   # run the statistical driver tests
python scripts/roi_analysis.py      # compute the ROI case + sensitivity
```

(`output/executive_summary.docx` and `business_case_dashboard.png` were
generated separately and are committed directly — see the project
history for the generation script if you want to rebuild them.)

## What I'd add with more time

- A real causal-inference approach (e.g. propensity score matching on
  customers who do vs. don't add tech support) to move the
  recommendation from associational toward causal, addressing the
  caveat stated above directly rather than just disclosing it
- A cohort-based churn forecast (this dataset is a single snapshot;
  combined with the time-series techniques from Project 5, a trend
  forecast would let the $1.67M figure become forward-looking)
- A/B test design (using Project 3's methodology) for piloting the
  retention program itself before full rollout, replacing the assumed
  30% success rate with a measured one

## Tech stack

pandas, scipy (chi-square, point-biserial correlation), matplotlib ·
`docx` (Node.js) for the executive summary Word document
