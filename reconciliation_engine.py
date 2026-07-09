"""
Settlement & Reconciliation Exception Agent - Core Engine
=========================================================
Rule-based reconciliation engine that detects settlement mismatches
and generates structured investigation memos for fintech operations.

Author: Kasturi Dash
Date: July 2026
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class ExceptionSeverity(Enum):
    """Severity levels for reconciliation exceptions."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    NONE = "none"


class ExceptionType(Enum):
    """Types of settlement reconciliation exceptions."""
    REFUND_ADJUSTMENT = "refund_adjustment"
    FEE_DEDUCTION = "fee_deduction"
    CHARGEBACK = "chargeback"
    FAILED_CAPTURE = "failed_capture"
    SETTLEMENT_DELAY = "settlement_delay"
    GST_DISCREPANCY = "gst_discrepancy"
    DUPLICATE_SETTLEMENT = "duplicate_settlement"
    MISSING_PAYOUT = "missing_payout"
    NONE = "none"


@dataclass
class SettlementCalculation:
    """Result of expected settlement calculation."""
    order_amount: float
    refund_amount: float
    mdr_amount: float
    gst_on_fee: float
    platform_fee: float
    total_deductions: float
    expected_settlement: float

    def to_dict(self) -> Dict:
        return {
            'order_amount': self.order_amount,
            'refund_amount': self.refund_amount,
            'mdr_amount': self.mdr_amount,
            'gst_on_fee': self.gst_on_fee,
            'platform_fee': self.platform_fee,
            'total_deductions': self.total_deductions,
            'expected_settlement': self.expected_settlement
        }


@dataclass
class ReconciliationResult:
    """Result of reconciliation check."""
    txn_id: str
    merchant_id: str
    expected_settlement: float
    actual_settlement: float
    mismatch_amount: float
    exception_type: ExceptionType
    exception_severity: ExceptionSeverity
    exception_reason: str
    recommended_action: str
    is_exception: bool

    def to_dict(self) -> Dict:
        return {
            'txn_id': self.txn_id,
            'merchant_id': self.merchant_id,
            'expected_settlement': self.expected_settlement,
            'actual_settlement': self.actual_settlement,
            'mismatch_amount': self.mismatch_amount,
            'exception_type': self.exception_type.value,
            'exception_severity': self.exception_severity.value,
            'exception_reason': self.exception_reason,
            'recommended_action': self.recommended_action,
            'is_exception': self.is_exception
        }


class SettlementCalculator:
    """Calculates expected settlement amount for a transaction."""

    GST_RATE = 0.18  # 18% GST on MDR
    PLATFORM_FEE_FIXED = 2.0  # Fixed platform fee
    PLATFORM_FEE_VARIABLE_RATE = 0.001  # 0.1% variable platform fee

    def calculate(self, order_amount: float, refund_amount: float, 
                  mdr_rate: float, payment_status: str) -> SettlementCalculation:
        """
        Calculate expected settlement amount.

        Formula: Expected = Order Amount - Refunds - MDR - GST(on MDR) - Platform Fee
        """
        if payment_status != 'captured':
            return SettlementCalculation(
                order_amount=order_amount,
                refund_amount=refund_amount,
                mdr_amount=0.0,
                gst_on_fee=0.0,
                platform_fee=0.0,
                total_deductions=0.0,
                expected_settlement=0.0
            )

        mdr_amount = round(order_amount * mdr_rate / 100, 2)
        gst_on_fee = round(mdr_amount * self.GST_RATE, 2)
        platform_fee = round(self.PLATFORM_FEE_FIXED + order_amount * self.PLATFORM_FEE_VARIABLE_RATE, 2)
        total_deductions = round(mdr_amount + gst_on_fee + platform_fee, 2)
        expected_settlement = round(order_amount - refund_amount - total_deductions, 2)

        return SettlementCalculation(
            order_amount=order_amount,
            refund_amount=refund_amount,
            mdr_amount=mdr_amount,
            gst_on_fee=gst_on_fee,
            platform_fee=platform_fee,
            total_deductions=total_deductions,
            expected_settlement=expected_settlement
        )


class ExceptionDetector:
    """Detects settlement mismatches and classifies exception types."""

    def __init__(self):
        self.calculator = SettlementCalculator()

    def detect(self, txn_id: str, merchant_id: str, order_amount: float,
               refund_amount: float, mdr_rate: float, payment_status: str,
               actual_settlement: float, settlement_date: Optional[str],
               expected_settlement_date: Optional[str],
               refund_status: str) -> ReconciliationResult:
        """
        Detect if there's a settlement mismatch and classify the exception.

        In production, this would integrate with actual settlement data from
        payment gateway APIs, bank reconciliation files, and merchant accounts.
        """
        # Calculate expected settlement
        calc = self.calculator.calculate(order_amount, refund_amount, mdr_rate, payment_status)
        expected = calc.expected_settlement

        # Determine if exception exists
        mismatch = round(abs(expected - actual_settlement), 2)
        is_exception = mismatch > 0.01 or payment_status == 'captured' and actual_settlement == 0 and expected > 0

        if not is_exception:
            return ReconciliationResult(
                txn_id=txn_id,
                merchant_id=merchant_id,
                expected_settlement=expected,
                actual_settlement=actual_settlement,
                mismatch_amount=0.0,
                exception_type=ExceptionType.NONE,
                exception_severity=ExceptionSeverity.NONE,
                exception_reason="Expected settlement matches actual settlement. All fee deductions, refund adjustments, and GST calculations are within tolerance.",
                recommended_action="No manual intervention required. Mark as reconciled.",
                is_exception=False
            )

        # Classify exception type based on mismatch characteristics
        # In production, this would use ML classification or rule-based matching
        # For simulation, we return a placeholder that gets overridden by
        # the synthetic data generator's more sophisticated logic

        return ReconciliationResult(
            txn_id=txn_id,
            merchant_id=merchant_id,
            expected_settlement=expected,
            actual_settlement=actual_settlement,
            mismatch_amount=mismatch,
            exception_type=ExceptionType.NONE,  # Will be set by data generator
            exception_severity=ExceptionSeverity.NONE,
            exception_reason="",
            recommended_action="",
            is_exception=True
        )


class InvestigationMemoGenerator:
    """Generates structured investigation memos for exceptions."""

    MEMO_TEMPLATES = {
        'refund_adjustment': {
            'severity': ExceptionSeverity.MEDIUM,
            'template': "Refund adjustment of ₹{amount} not accounted for in expected settlement. Customer refund processed post-settlement calculation.",
            'action': "Route to finance reconciliation team. Verify supporting documents (refund proof, customer communication). Resolve within T+3 business days."
        },
        'fee_deduction': {
            'severity': ExceptionSeverity.LOW,
            'template': "Additional fee deduction of ₹{amount} applied. Possible reason: chargeback penalty, instant settlement upgrade fee, or penalty for high refund ratio.",
            'action': "Auto-monitor. If unresolved after T+5, escalate to manual review. Log for pattern analysis."
        },
        'chargeback': {
            'severity': ExceptionSeverity.HIGH,
            'template': "Chargeback raised by customer bank for ₹{amount}. Additional ₹100 chargeback fee deducted. Investigation required: check delivery proof and dispute validity.",
            'action': "Immediate ops review. Escalate to merchant risk team. Hold future settlements until resolved. Generate debit note if overpaid."
        },
        'failed_capture': {
            'severity': ExceptionSeverity.HIGH,
            'template': "Payment authorized but capture failed during settlement window. Order amount ₹{amount} was blocked but never captured. Reconciliation shows auth-capture mismatch.",
            'action': "Immediate ops review. Escalate to technical team. Verify auth logs and capture status. Reverse auth hold if capture failed."
        },
        'settlement_delay': {
            'severity': ExceptionSeverity.LOW,
            'template': "Settlement delayed by {days} days. Expected: {expected_date}, Actual: {actual_date}. Possible reason: bank NEFT delay, weekend/holiday, or risk-hold by acquiring bank.",
            'action': "Auto-monitor. If unresolved after T+5, escalate to manual review. Log for pattern analysis."
        },
        'gst_discrepancy': {
            'severity': ExceptionSeverity.MEDIUM,
            'template': "GST calculation discrepancy of ₹{amount}. Expected GST on MDR: ₹{expected_gst}, Actual GST deducted: ₹{actual_gst}. Verify GST rate application and invoice matching.",
            'action': "Route to finance reconciliation team. Verify GST invoice and rate application. Resolve within T+3 business days."
        },
        'duplicate_settlement': {
            'severity': ExceptionSeverity.HIGH,
            'template': "Duplicate settlement detected. Amount credited twice: ₹{amount} × 2 = ₹{total}. Immediate recovery required to prevent overpayment.",
            'action': "Immediate ops review. Initiate recovery from merchant account. Generate debit note. Escalate to compliance if merchant refuses."
        },
        'missing_payout': {
            'severity': ExceptionSeverity.HIGH,
            'template': "Settlement not credited to merchant account despite successful capture. Bank UTR missing. Verify NEFT/RTGS trace, beneficiary account status, and bank reconciliation.",
            'action': "Immediate ops review. Escalate to bank relationship team. Verify beneficiary account status. Re-initiate settlement if account valid."
        }
    }

    def generate(self, exception_type: str, **kwargs) -> Dict:
        """
        Generate investigation memo for a given exception type.

        Args:
            exception_type: Type of exception
            **kwargs: Context-specific parameters (amount, days, dates, etc.)

        Returns:
            Dict containing memo text, severity, and recommended action
        """
        template_info = self.MEMO_TEMPLATES.get(exception_type, {
            'severity': ExceptionSeverity.MEDIUM,
            'template': "Unclassified exception detected. Manual review required.",
            'action': "Route to manual review team for investigation."
        })

        memo_text = template_info['template'].format(**kwargs)

        return {
            'memo_text': memo_text,
            'severity': template_info['severity'].value,
            'recommended_action': template_info['action']
        }


class ReconciliationEngine:
    """
    Main reconciliation engine combining calculator, detector, and memo generator.

    This simulates the production pipeline that a fintech payment aggregator
    like Razorpay would run daily to reconcile merchant settlements.
    """

    def __init__(self):
        self.calculator = SettlementCalculator()
        self.detector = ExceptionDetector()
        self.memo_generator = InvestigationMemoGenerator()

    def process_transaction(self, txn: Dict) -> Dict:
        """
        Process a single transaction through the full reconciliation pipeline.

        Pipeline: Calculate Expected → Detect Mismatch → Classify Exception → Generate Memo
        """
        # Step 1: Calculate expected settlement
        calc = self.calculator.calculate(
            order_amount=txn['order_amount'],
            refund_amount=txn['refund_amount'],
            mdr_rate=txn['mdr_rate'],
            payment_status=txn['payment_status']
        )

        # Step 2: Detect mismatch (in production, actual_settlement comes from bank feed)
        # For simulation, we use the pre-generated actual_settlement
        expected = calc.expected_settlement
        actual = txn.get('actual_settlement', expected)
        mismatch = round(abs(expected - actual), 2)

        # Step 3: Determine if exception
        is_exception = mismatch > 0.01 or (txn['payment_status'] == 'captured' and actual == 0 and expected > 0)

        result = {
            'txn_id': txn['txn_id'],
            'merchant_id': txn['merchant_id'],
            'expected_settlement': expected,
            'actual_settlement': actual,
            'mismatch_amount': mismatch,
            'is_exception': is_exception,
            'exception_type': 'none',
            'exception_severity': 'none',
            'exception_reason': '',
            'recommended_action': ''
        }

        if is_exception and txn.get('exception_type') != 'none':
            # Step 4: Generate investigation memo
            exc_type = txn['exception_type']
            memo = self.memo_generator.generate(
                exc_type,
                amount=mismatch,
                days=txn.get('delay_days', 5),
                expected_date=txn.get('expected_settlement_date', ''),
                actual_date=txn.get('settlement_date', ''),
                expected_gst=calc.gst_on_fee,
                actual_gst=round(calc.gst_on_fee + np.random.uniform(-20, 20), 2),
                total=actual
            )

            result['exception_type'] = exc_type
            result['exception_severity'] = memo['severity']
            result['exception_reason'] = txn.get('exception_reason', memo['memo_text'])
            result['recommended_action'] = memo['recommended_action']

        return result

    def process_batch(self, transactions_df: pd.DataFrame) -> pd.DataFrame:
        """
        Process a batch of transactions through the reconciliation pipeline.

        Returns DataFrame with original data + reconciliation results.
        """
        results = []
        for _, txn in transactions_df.iterrows():
            result = self.process_transaction(txn.to_dict())
            results.append(result)

        results_df = pd.DataFrame(results)
        return pd.concat([transactions_df.reset_index(drop=True), results_df], axis=1)

    def generate_summary_report(self, results_df: pd.DataFrame) -> Dict:
        """
        Generate executive summary of reconciliation results.

        Returns metrics for dashboard display and ops reporting.
        """
        captured = results_df[results_df['payment_status'] == 'captured']
        exceptions = results_df[results_df['is_exception'] == True]

        return {
            'total_transactions': len(results_df),
            'captured_transactions': len(captured),
            'total_exceptions': len(exceptions),
            'exception_rate': round(len(exceptions) / len(captured) * 100, 2) if len(captured) > 0 else 0,
            'total_mismatch_amount': round(exceptions['mismatch_amount'].sum(), 2),
            'avg_mismatch_amount': round(exceptions['mismatch_amount'].mean(), 2) if len(exceptions) > 0 else 0,
            'high_severity_count': len(exceptions[exceptions['exception_severity'] == 'high']),
            'merchants_with_exceptions': exceptions['merchant_id'].nunique(),
            'total_volume': round(captured['order_amount'].sum(), 2),
            'total_settled': round(captured['actual_settlement'].sum(), 2),
            'exception_breakdown': exceptions['exception_type'].value_counts().to_dict(),
            'severity_breakdown': exceptions['exception_severity'].value_counts().to_dict()
        }


def main():
    """Demo: Run reconciliation engine on sample data."""
    print("=" * 60)
    print("Settlement & Reconciliation Exception Agent - Engine Demo")
    print("=" * 60)

    engine = ReconciliationEngine()

    # Sample transaction
    sample_txn = {
        'txn_id': 'TXN600001',
        'merchant_id': 'MER2001',
        'order_amount': 5000.00,
        'refund_amount': 0.00,
        'mdr_rate': 2.5,
        'payment_status': 'captured',
        'actual_settlement': 4750.00,  # Expected: 5000 - 125 - 22.5 - 7 = 4845.50
        'exception_type': 'fee_deduction',
        'exception_reason': 'Additional fee deduction applied'
    }

    print("\n[Sample Transaction]")
    result = engine.process_transaction(sample_txn)
    print(f"  Order Amount: ₹{result['expected_settlement'] + result['mismatch_amount']:.2f}")
    print(f"  Expected Settlement: ₹{result['expected_settlement']:.2f}")
    print(f"  Actual Settlement: ₹{result['actual_settlement']:.2f}")
    print(f"  Mismatch: ₹{result['mismatch_amount']:.2f}")
    print(f"  Exception: {result['exception_type']}")
    print(f"  Severity: {result['exception_severity']}")
    print(f"  Action: {result['recommended_action']}")

    print("\n" + "=" * 60)
    print("Engine ready for batch processing.")
    print("=" * 60)


if __name__ == '__main__':
    main()
