"""
Settlement & Reconciliation Exception Agent - Synthetic Data Generator
=====================================================================
Generates realistic merchant profiles, transaction data, and settlement records
for simulating fintech payment aggregator reconciliation workflows.

Author: Kasturi Dash
Date: July 2026
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import json

# Configuration
N_MERCHANTS = 80
N_TRANSACTIONS = 1200
START_DATE = datetime(2026, 5, 1)
END_DATE = datetime(2026, 6, 30)
RANDOM_SEED = 2024

np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

# Merchant categories and risk profiles
MERCHANT_CATEGORIES = [
    'E-commerce', 'SaaS', 'Food & Beverage', 'EdTech', 'Travel',
    'Healthcare', 'Retail', 'Logistics', 'Gaming', 'Financial Services'
]

RISK_PROFILES = ['low', 'medium', 'high']
RISK_WEIGHTS = [0.50, 0.35, 0.15]

# Exception types and their characteristics
EXCEPTION_TYPES = {
    'refund_adjustment': {
        'probability_weight': 0.22,
        'severity': 'medium',
        'description': 'Refund processed post-settlement calculation'
    },
    'fee_deduction': {
        'probability_weight': 0.18,
        'severity': 'low',
        'description': 'Additional penalty or upgrade fee applied'
    },
    'chargeback': {
        'probability_weight': 0.15,
        'severity': 'high',
        'description': 'Customer dispute raised with bank'
    },
    'failed_capture': {
        'probability_weight': 0.12,
        'severity': 'high',
        'description': 'Auth-capture mismatch in settlement window'
    },
    'settlement_delay': {
        'probability_weight': 0.15,
        'severity': 'low',
        'description': 'Settlement arrived beyond T+N cycle'
    },
    'gst_discrepancy': {
        'probability_weight': 0.10,
        'severity': 'medium',
        'description': 'GST calculation mismatch on MDR'
    },
    'duplicate_settlement': {
        'probability_weight': 0.05,
        'severity': 'high',
        'description': 'Amount credited twice to merchant'
    },
    'missing_payout': {
        'probability_weight': 0.03,
        'severity': 'high',
        'description': 'Capture succeeded but no bank credit'
    }
}


def generate_merchants(n=N_MERCHANTS):
    """Generate synthetic merchant profiles with risk-based attributes."""
    merchants = []

    for i in range(n):
        mid = f"MER{2000 + i}"
        category = random.choice(MERCHANT_CATEGORIES)
        risk_profile = np.random.choice(RISK_PROFILES, p=RISK_WEIGHTS)

        # MDR rate correlates with risk and category
        base_mdr = 1.5 if risk_profile == 'low' else 2.2 if risk_profile == 'medium' else 2.8
        category_adjustment = np.random.uniform(-0.3, 0.5)
        mdr_rate = round(max(1.2, min(3.5, base_mdr + category_adjustment)), 2)

        # Settlement cycle: T+0 (20%), T+1 (60%), T+2 (20%)
        settlement_cycle = np.random.choice([0, 1, 2], p=[0.2, 0.6, 0.2])

        merchants.append({
            'merchant_id': mid,
            'merchant_name': f"{category} Store {mid}",
            'category': category,
            'risk_profile': risk_profile,
            'mdr_rate': mdr_rate,
            'settlement_cycle': settlement_cycle,
            'gst_number': f"27AABC{np.random.randint(10000, 99999)}Z1Z5",
            'bank_account': f"{np.random.randint(10000000000, 99999999999)}"
        })

    return pd.DataFrame(merchants)


def generate_transactions(merchants_df, n=N_TRANSACTIONS):
    """Generate synthetic transactions with realistic exception injection."""
    transactions = []

    for i in range(n):
        merchant = merchants_df.sample(1).iloc[0]
        mid = merchant['merchant_id']

        # Transaction date within range
        days_offset = random.randint(0, (END_DATE - START_DATE).days)
        txn_date = START_DATE + timedelta(days=days_offset)

        # Order amount: log-normal distribution (realistic for e-commerce)
        order_amount = round(np.random.lognormal(5.5, 1.2), 2)
        order_amount = max(50, min(order_amount, 50000))

        # Payment status: 92% captured, 5% failed, 3% pending
        payment_status = np.random.choice(
            ['captured', 'failed', 'pending'], 
            p=[0.92, 0.05, 0.03]
        )

        # Payment method distribution
        payment_method = np.random.choice(
            ['UPI', 'Card', 'NetBanking', 'Wallet', 'EMI'],
            p=[0.40, 0.35, 0.15, 0.08, 0.02]
        )

        # Refund logic (only for captured, ~8% refund rate)
        refund_amount = 0
        refund_status = 'none'
        if payment_status == 'captured' and random.random() < 0.08:
            refund_amount = round(order_amount * np.random.uniform(0.3, 1.0), 2)
            refund_status = np.random.choice(['processed', 'pending'], p=[0.85, 0.15])

        # Fee calculations
        mdr_amount = round(order_amount * merchant['mdr_rate'] / 100, 2) if payment_status == 'captured' else 0
        gst_on_fee = round(mdr_amount * 0.18, 2)
        platform_fee = round(2.0 + order_amount * 0.001, 2) if payment_status == 'captured' else 0
        total_deductions = round(mdr_amount + gst_on_fee + platform_fee, 2)

        # Expected settlement (only for captured)
        expected_settlement = round(order_amount - refund_amount - total_deductions, 2) if payment_status == 'captured' else 0

        # Settlement date calculation
        settlement_date = None
        if payment_status == 'captured':
            cycle_days = int(merchant['settlement_cycle']) + np.random.randint(0, 2)
            settlement_date = txn_date + timedelta(days=int(cycle_days))
            # 5% chance of delay
            if random.random() < 0.05:
                settlement_date += timedelta(days=int(np.random.randint(1, 5)))

        # Exception injection
        actual_settlement = expected_settlement
        exception_type = 'none'
        exception_reason = ''
        exception_severity = 'none'

        if payment_status == 'captured' and expected_settlement > 0:
            # Base exception probability adjusted by risk profile
            base_prob = 0.08
            if merchant['risk_profile'] == 'high':
                base_prob = 0.20
            elif merchant['risk_profile'] == 'medium':
                base_prob = 0.12

            if random.random() < base_prob:
                exception_type = np.random.choice(
                    list(EXCEPTION_TYPES.keys()),
                    p=[v['probability_weight'] for v in EXCEPTION_TYPES.values()]
                )
                exc_info = EXCEPTION_TYPES[exception_type]
                exception_severity = exc_info['severity']

                # Calculate actual settlement based on exception type
                if exception_type == 'refund_adjustment':
                    missing_refund = round(refund_amount * np.random.uniform(0.2, 0.8), 2) if refund_amount > 0 else round(order_amount * 0.1, 2)
                    actual_settlement = round(expected_settlement - missing_refund, 2)
                    exception_reason = f"Refund adjustment of ₹{missing_refund} not accounted for in expected settlement. Customer refund processed post-settlement calculation."

                elif exception_type == 'fee_deduction':
                    extra_fee = round(np.random.uniform(5, 50), 2)
                    actual_settlement = round(expected_settlement - extra_fee, 2)
                    exception_reason = f"Additional fee deduction of ₹{extra_fee} applied. Possible reason: chargeback penalty, instant settlement upgrade fee, or penalty for high refund ratio."

                elif exception_type == 'chargeback':
                    cb_amount = round(order_amount * np.random.uniform(0.5, 1.0), 2)
                    actual_settlement = round(expected_settlement - cb_amount - 100, 2)
                    exception_reason = f"Chargeback raised by customer bank for ₹{cb_amount}. Additional ₹100 chargeback fee deducted. Investigation required: check delivery proof and dispute validity."

                elif exception_type == 'failed_capture':
                    actual_settlement = 0
                    exception_reason = f"Payment authorized but capture failed during settlement window. Order amount ₹{order_amount} was blocked but never captured. Reconciliation shows auth-capture mismatch."

                elif exception_type == 'settlement_delay':
                    actual_settlement = expected_settlement
                    delay_days = int(np.random.randint(3, 10))
                    settlement_date = settlement_date + timedelta(days=delay_days) if settlement_date else None
                    expected_settle_date = txn_date + timedelta(days=int(merchant['settlement_cycle']))
                    exception_reason = f"Settlement delayed by {delay_days} days. Expected: {expected_settle_date.strftime('%d-%b')}, Actual: {settlement_date.strftime('%d-%b') if settlement_date else 'N/A'}. Possible reason: bank NEFT delay, weekend/holiday, or risk-hold by acquiring bank."

                elif exception_type == 'gst_discrepancy':
                    gst_diff = round(np.random.uniform(-20, 20), 2)
                    actual_settlement = round(expected_settlement - gst_diff, 2)
                    exception_reason = f"GST calculation discrepancy of ₹{abs(gst_diff)}. Expected GST on MDR: ₹{gst_on_fee}, Actual GST deducted: ₹{round(gst_on_fee + gst_diff, 2)}. Verify GST rate application and invoice matching."

                elif exception_type == 'duplicate_settlement':
                    actual_settlement = round(expected_settlement * 2, 2)
                    exception_reason = f"Duplicate settlement detected. Amount credited twice: ₹{expected_settlement} × 2 = ₹{actual_settlement}. Immediate recovery required to prevent overpayment."

                elif exception_type == 'missing_payout':
                    actual_settlement = 0
                    exception_reason = f"Settlement not credited to merchant account despite successful capture. Bank UTR missing. Verify NEFT/RTGS trace, beneficiary account status, and bank reconciliation."

        mismatch_amount = round(abs(expected_settlement - actual_settlement), 2) if exception_type != 'none' else 0

        transactions.append({
            'txn_id': f"TXN{600000 + i}",
            'merchant_id': mid,
            'merchant_name': merchant['merchant_name'],
            'category': merchant['category'],
            'risk_profile': merchant['risk_profile'],
            'txn_date': txn_date.strftime('%Y-%m-%d'),
            'settlement_date': settlement_date.strftime('%Y-%m-%d') if settlement_date else None,
            'payment_method': payment_method,
            'payment_status': payment_status,
            'order_amount': round(order_amount, 2),
            'refund_amount': round(refund_amount, 2),
            'refund_status': refund_status,
            'mdr_rate': merchant['mdr_rate'],
            'mdr_amount': round(mdr_amount, 2),
            'gst_on_fee': round(gst_on_fee, 2),
            'platform_fee': round(platform_fee, 2),
            'total_deductions': round(total_deductions, 2),
            'expected_settlement': round(expected_settlement, 2),
            'actual_settlement': round(actual_settlement, 2),
            'mismatch_amount': round(mismatch_amount, 2),
            'exception_type': exception_type,
            'exception_reason': exception_reason,
            'exception_severity': exception_severity,
            'settlement_cycle': int(merchant['settlement_cycle'])
        })

    return pd.DataFrame(transactions)


def main():
    """Generate and save synthetic datasets."""
    print("=" * 60)
    print("Settlement & Reconciliation Exception Agent - Data Generator")
    print("=" * 60)

    # Generate merchants
    print("\n[1/3] Generating merchant profiles...")
    merchants_df = generate_merchants()
    merchants_df.to_csv('merchants.csv', index=False)
    print(f"      ✓ {len(merchants_df)} merchants created → merchants.csv")

    # Generate transactions
    print("\n[2/3] Generating transaction records...")
    transactions_df = generate_transactions(merchants_df)
    transactions_df.to_csv('transactions.csv', index=False)
    print(f"      ✓ {len(transactions_df)} transactions created → transactions.csv")

    # Summary statistics
    print("\n[3/3] Summary Statistics:")
    captured = transactions_df[transactions_df['payment_status'] == 'captured']
    exceptions = transactions_df[transactions_df['exception_type'] != 'none']

    print(f"      Total transactions: {len(transactions_df)}")
    print(f"      Captured for settlement: {len(captured)}")
    print(f"      Total exceptions: {len(exceptions)}")
    print(f"      Exception rate: {len(exceptions)/len(captured)*100:.2f}%")
    print(f"      Total mismatch amount: ₹{exceptions['mismatch_amount'].sum():,.2f}")
    print(f"\n      Exception breakdown:")
    print(exceptions['exception_type'].value_counts().to_string())
    print(f"\n      Severity breakdown:")
    print(exceptions['exception_severity'].value_counts().to_string())

    print("\n" + "=" * 60)
    print("Data generation complete. Files saved to current directory.")
    print("=" * 60)


if __name__ == '__main__':
    main()
