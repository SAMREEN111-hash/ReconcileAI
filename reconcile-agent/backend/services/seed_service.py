"""Generates realistic Indian fintech transaction data for demo."""

from datetime import datetime, timedelta
import random
import uuid

COUNTERPARTIES = [
    "Reliance Industries Ltd", "Tata Consultancy Services",
    "HDFC Bank Ltd", "ICICI Bank", "Infosys Ltd",
    "Wipro Technologies", "Bajaj Finance", "Axis Bank",
    "Mahindra & Mahindra", "Sun Pharma"
]

DESCRIPTIONS = [
    "Vendor Payment - Q3 Invoice",
    "Salary Disbursement",
    "GST Settlement",
    "Equipment Purchase",
    "Software License Fee",
    "Consulting Charges",
    "Rent Payment",
    "Insurance Premium",
    "Loan Repayment",
    "Dividend Payment"
]


def generate_transaction_pairs(count: int = 20):
    """
    Generates matched/unmatched/partial transaction pairs.
    Returns bank_txns and erp_txns lists.
    """
    bank_txns = []
    erp_txns = []
    base_date = datetime.utcnow() - timedelta(days=30)

    for i in range(count):
        amount = round(random.uniform(10000, 500000), 2)
        counterparty = random.choice(COUNTERPARTIES)
        description = random.choice(DESCRIPTIONS)
        txn_date = base_date + timedelta(days=random.randint(0, 28))
        
        bank_ref = f"BANK-{uuid.uuid4().hex[:8].upper()}"
        erp_ref = f"ERP-{uuid.uuid4().hex[:8].upper()}"

        scenario = random.choices(
            ["exact", "near", "partial", "exception"],
            weights=[40, 25, 20, 15]
        )[0]

        bank_txn = {
            "ref_id": bank_ref,
            "source": "BANK",
            "amount": amount,
            "currency": "INR",
            "description": description,
            "txn_date": txn_date.isoformat(),
            "counterparty": counterparty
        }

        if scenario == "exact":
            erp_txn = {
                "ref_id": erp_ref,
                "source": "ERP",
                "amount": amount,
                "currency": "INR",
                "description": description,
                "txn_date": (txn_date + timedelta(days=random.randint(0, 1))).isoformat(),
                "counterparty": counterparty
            }
        elif scenario == "near":
            erp_txn = {
                "ref_id": erp_ref,
                "source": "ERP",
                "amount": round(amount * random.uniform(0.995, 1.005), 2),
                "currency": "INR",
                "description": description + " (ERP)",
                "txn_date": (txn_date + timedelta(days=random.randint(1, 4))).isoformat(),
                "counterparty": counterparty
            }
        elif scenario == "partial":
            erp_txn = {
                "ref_id": erp_ref,
                "source": "ERP",
                "amount": round(amount * random.uniform(0.96, 1.04), 2),
                "currency": "INR",
                "description": description,
                "txn_date": (txn_date + timedelta(days=random.randint(3, 7))).isoformat(),
                "counterparty": counterparty
            }
        else:
            # Exception — ERP txn is very different
            erp_txn = {
                "ref_id": erp_ref,
                "source": "ERP",
                "amount": round(amount * random.uniform(0.5, 1.5), 2),
                "currency": "INR",
                "description": random.choice(DESCRIPTIONS),
                "txn_date": (txn_date + timedelta(days=random.randint(10, 20))).isoformat(),
                "counterparty": random.choice(COUNTERPARTIES)
            }

        bank_txns.append(bank_txn)
        erp_txns.append(erp_txn)

    return bank_txns, erp_txns
