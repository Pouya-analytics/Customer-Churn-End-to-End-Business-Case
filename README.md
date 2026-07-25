# Customer Churn — End-to-End Business Case

I built this as the capstone because everything else in this portfolio
is a technical demonstration. This one answers a business question:
should we invest in a retention program, who do we target, and what
return should we expect? That's what a client actually pays for.

---

## What I built

Raw data → statistical driver analysis → financial ROI with
sensitivity testing → a 3-page executive Word document ready to
present to a VP.

---

## The finding

Contract type is the single largest churn driver — a 15x difference
between month-to-month (42.7%) and two-year contracts (2.8%). Every
driver tested with a chi-square test, ranked by effect size not just
significance, because with 7,000+ rows almost everything is
statistically significant.

| Driver | Spread |
|---|---|
| Contract type | 39.9 pts |
| Internet service | 34.5 pts |
| Online security | 34.4 pts |
| Tech support | 34.2 pts |
| Payment method | 30.0 pts |

---

## The ROI case

Target segment: month-to-month customers with no tech support and no
online security. Churn rate 47.8% vs 26.5% overall. 1,405 currently
active customers.

| | |
|---|---|
| Program cost | $70,250 |
| Revenue saved (12 months) | $277,757 |
| Net benefit | $207,507 |
| ROI | 295% |
| Break-even success rate | **7.6%** |

The 7.6% break-even is the most important number. The program is
profitable even if it's four times less effective than assumed.

---

## One data quality fix

TotalCharges loaded as a string because 11 rows had blank values.
Rather than drop them or impute something, I checked directly: all 11
had tenure=0 — brand new customers with no charges yet. Set to 0,
consistent with what zero tenure actually means.

---

## Caveats stated explicitly

The driver analysis is associational, not causal. Customers without
tech support churn more — that doesn't prove adding tech support
fixes it. The program targets a high-risk segment, not a proven
mechanism. A small pilot should measure the actual success rate before
committing full budget.

---

## How to run it

```bash
pip install -r requirements.txt
python scripts/clean_data.py
python scripts/driver_analysis.py
python scripts/roi_analysis.py
```

The executive summary is at `output/executive_summary.docx`.

---

## Stack

pandas · scipy · matplotlib · docx (Node.js)
