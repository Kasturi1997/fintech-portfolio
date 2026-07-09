# Settlement & Reconciliation Exception Agent

> **Live Dashboard:** [https://yourusername.github.io/fintech-portfolio/]

## Overview

Automated reconciliation engine that detects settlement mismatches between expected and actual merchant payouts, and generates structured investigation memos for fintech operations teams. This project simulates the daily reconciliation workflow that payment aggregators like **Razorpay** run to ensure every rupee is correctly settled to merchants.

## The Problem

Payment aggregators process millions of transactions daily. Every "captured" transaction must eventually be settled to the merchant's bank account after deducting:
- **MDR** (Merchant Discount Rate): 1.5%–3.0% of order amount
- **GST on MDR**: 18% of the MDR amount
- **Platform Fee**: Fixed ₹2 + 0.1% variable fee
- **Refunds**: Customer-initiated refund adjustments
- **Chargebacks**: Customer bank disputes

When the **actual settlement** doesn't match the **expected settlement**, operations teams spend hours manually investigating. This project automates that entire pipeline.

## Architecture

```
Order → Payment Capture → Fee Calculation → Expected Settlement
                                    ↓
                           Actual Settlement (from bank feed)
                                    ↓
                           Exception Detection Engine
                                    ↓
                           Investigation Memo Generator
                                    ↓
                           Ops Triage (High/Medium/Low)
```

## Key Features

### 1. Expected Settlement Calculator
- **Formula:** `Order − Refunds − MDR − GST(18% on MDR) − Platform Fee`
- Each merchant has a custom MDR rate based on risk profile and category
- GST is calculated on MDR, not on order amount (regulatory compliance)

### 2. Exception Detection (8 Types)

| Exception Type | Severity | Description |
|---------------|----------|-------------|
| **Refund Adjustment** | Medium | Refund processed after settlement calculation |
| **Fee Deduction** | Low | Additional penalty/upgrade fee applied |
| **Chargeback** | High | Customer bank dispute + ₹100 penalty |
| **Failed Capture** | High | Auth-capture mismatch (authorized but never captured) |
| **Settlement Delay** | Low | Settlement arrived beyond T+N cycle |
| **GST Discrepancy** | Medium | GST calculation mismatch on MDR |
| **Duplicate Settlement** | High | Amount credited twice (overpayment) |
| **Missing Payout** | High | Capture succeeded but no bank credit (UTR missing) |

### 3. Risk-Adjusted Monitoring
- **Low-risk merchants:** 8% exception probability, standard T+1 reconciliation
- **Medium-risk merchants:** 12% exception probability, enhanced monitoring
- **High-risk merchants:** 20% exception probability, daily reconciliation instead of T+1

### 4. Investigation Memo Agent
When an exception is detected, the system auto-generates a structured memo with:
- **Probable cause** explanation (context-aware, not just numbers)
- **Financial impact** (mismatch amount, delta %)
- **Supporting evidence** (refund status, GST invoice, chargeback notice)
- **Recommended action** (auto-resolve, manual review, or immediate escalation)
- **Audit trail** (transaction ID, timestamps, resolution status)

## Dataset

- **80 merchants** across 10 categories (E-commerce, SaaS, F&B, EdTech, Travel, etc.)
- **1,200 transactions** (May–June 2026)
- **1,108 captured** for settlement
- **127 exceptions** detected (11.46% exception rate)
- **₹28,297** total mismatch value

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Data Generation | Python, Pandas, NumPy |
| Reconciliation Engine | Python (dataclasses, enums, rule engine) |
| Analysis | Jupyter Notebook, Matplotlib, Seaborn |
| Dashboard | HTML5, CSS3, Canvas API, Vanilla JavaScript |
| Deployment | GitHub Pages (free hosting) |

## Repository Structure

```
fintech-portfolio/
├── index.html                          ← Live interactive dashboard
├── README.md                           ← This file
├── data/
│   └── generate_synthetic_data.py    ← Merchant & transaction generator
├── engine/
│   └── reconciliation_engine.py        ← Core detection & memo logic
├── notebooks/
│   └── settlement_analysis.ipynb     ← EDA & validation
└── screenshots/
    └── dashboard_preview.png           ← For LinkedIn/GitHub preview
```

## How to Run

### 1. Generate Data
```bash
cd data
python generate_synthetic_data.py
# Outputs: merchants.csv, transactions.csv
```

### 2. Run Analysis
```bash
cd notebooks
jupyter notebook settlement_analysis.ipynb
```

### 3. Deploy Dashboard
```bash
# Push index.html to GitHub
# Enable GitHub Pages in Settings
# Your dashboard is live at: https://yourusername.github.io/fintech-portfolio/
```

## Key Metrics (from Dashboard)

| Metric | Value |
|--------|-------|
| Total Transactions | 1,200 |
| Captured for Settlement | 1,108 |
| Exception Rate | 11.46% |
| Total Mismatch Amount | ₹28,297.41 |
| High Severity Cases | 45 |
| Merchants Affected | 64 |
| Total GMV Processed | ₹564,512.89 |
| Total Settled | ₹487,941.31 |

## Why This Matters for Fintech

1. **Scale:** Razorpay processes billions of transactions. Manual reconciliation doesn't scale.
2. **Accuracy:** A 1% settlement error at scale means crores of rupees mis-settled.
3. **Speed:** Merchants expect T+0/T+1 settlement. Delays hurt trust.
4. **Compliance:** RBI mandates proper settlement audit trails for payment aggregators.
5. **Cost:** Automated exception detection reduces ops headcount by 70%+.

## Interview Talking Points

**Q: Why settlements?**
> Razorpay handles T+0/T+1/T+2 settlements for millions of merchants. Settlement mismatches are the #1 support ticket. Automating this saves ops hours daily.

**Q: How do you calculate expected settlement?**
> `Order Amount − Refunds − MDR − GST(18% on MDR) − Platform Fee`. Each merchant has a custom MDR rate (1.5%–3%).

**Q: How do exceptions get detected?**
> Delta between expected and actual ≠ 0, or settlement date exceeds T+N cycle, or actual settlement is zero despite successful capture.

**Q: What makes this "agentic"?**
> The system doesn't just flag numbers — it generates structured investigation memos with probable cause, financial impact, and recommended next action. Human reviews, AI drafts.

**Q: How is risk profiling used?**
> High-risk merchants (20% exception probability) get daily reconciliation. Low-risk (8%) get standard T+1. This mirrors how fintechs allocate ops resources.

## About the Author

**Kasturi Dash** — Credit Risk Analyst with 2+ years at Kotak Mahindra Bank, transitioning to fintech. Background in corporate credit appraisal (CIBIL, FOIR, DSCR, CAM reports) combined with fintech's alternative-data approach to risk and operations.

- 📧 kasturidash1997@gmail.com
- 📍 Bengaluru, India
- 🔗 [LinkedIn](https://linkedin.com/in/yourprofile) *(update with your link)*

## License

This project is built with synthetic data for portfolio demonstration. Not based on real merchant or transaction information.

---

**Built for:** Razorpay, Stripe, PayU, and other payment aggregator fintech roles.
