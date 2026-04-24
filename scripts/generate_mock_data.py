"""
Generate HIPAA-safe synthetic claims data for testing the analytics pipeline.

Usage:
    python generate_mock_data.py --rows 100000 --output data/raw/
"""
import argparse
import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


SPECIALTIES = ["Cardiology", "Orthopedics", "Internal Medicine",
               "Pediatrics", "Dermatology", "Radiology", "Emergency"]
REGIONS = ["Northeast", "Southeast", "Midwest", "West", "Southwest"]
LINES_OF_BUSINESS = ["COMMERCIAL", "MEDICARE", "MEDICAID"]
CLAIM_STATUSES = ["PAID", "DENIED", "PENDING", "ADJUSTED"]
CPT_CODES = ["99213", "99214", "99215", "93000", "71020", "80053", "36415"]
ICD10 = ["E11.9", "I10", "J45.909", "M54.5", "K21.9", "F41.1", "N39.0"]


def generate_providers(n=4000):
    return pd.DataFrame({
        "provider_id": [f"P{i:06d}" for i in range(1, n + 1)],
        "provider_specialty": np.random.choice(SPECIALTIES, n),
        "provider_region": np.random.choice(REGIONS, n),
        "provider_type": np.random.choice(["INDIVIDUAL", "GROUP", "FACILITY"], n),
        "credentialing_date": [
            (datetime(2015, 1, 1) + timedelta(days=random.randint(0, 3500))).date()
            for _ in range(n)
        ],
        "is_active": np.random.choice([True, False], n, p=[0.95, 0.05]),
    })


def generate_members(n=50000):
    return pd.DataFrame({
        "member_id": [f"M{i:08d}" for i in range(1, n + 1)],
        "enrollment_date": [
            (datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1800))).date()
            for _ in range(n)
        ],
        "line_of_business": np.random.choice(LINES_OF_BUSINESS, n),
    })


def generate_claims(n, providers, members):
    service_dates = [datetime(2024, 1, 1) + timedelta(days=random.randint(0, 730))
                     for _ in range(n)]
    submission_lag = np.random.randint(0, 30, n)
    payment_lag = np.random.randint(5, 60, n)

    billed = np.round(np.random.lognormal(mean=5.5, sigma=0.9, size=n), 2)
    # Inject ~2% fraud-like outliers with inflated billing
    outliers = np.random.choice(n, size=int(n * 0.02), replace=False)
    billed[outliers] *= np.random.uniform(5, 15, size=len(outliers))

    allowed = np.round(billed * np.random.uniform(0.4, 0.85, n), 2)
    paid = np.round(allowed * np.random.uniform(0.7, 1.0, n), 2)

    return pd.DataFrame({
        "claim_id": [f"C{i:010d}" for i in range(1, n + 1)],
        "member_id": np.random.choice(members["member_id"], n),
        "provider_id": np.random.choice(providers["provider_id"], n),
        "service_date": [d.date() for d in service_dates],
        "submission_date": [
            (sd + timedelta(days=int(lag))).date()
            for sd, lag in zip(service_dates, submission_lag)
        ],
        "paid_date": [
            (sd + timedelta(days=int(sl + pl))).date()
            for sd, sl, pl in zip(service_dates, submission_lag, payment_lag)
        ],
        "diagnosis_code": np.random.choice(ICD10, n),
        "procedure_code": np.random.choice(CPT_CODES, n),
        "place_of_service": np.random.choice(["OFFICE", "INPATIENT", "OUTPATIENT", "ER"], n),
        "billed_amount": billed,
        "allowed_amount": allowed,
        "paid_amount": paid,
        "claim_status": np.random.choice(CLAIM_STATUSES, n, p=[0.75, 0.12, 0.08, 0.05]),
        "line_of_business": np.random.choice(LINES_OF_BUSINESS, n),
    })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=100_000)
    parser.add_argument("--output", type=str, default="data/raw/")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    np.random.seed(args.seed)
    random.seed(args.seed)

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    print(f"Generating {args.rows:,} claims...")
    providers = generate_providers(4000)
    members = generate_members(50000)
    claims = generate_claims(args.rows, providers, members)

    providers.to_csv(out / "providers.csv", index=False)
    members.to_csv(out / "members.csv", index=False)
    claims.to_csv(out / "claims.csv", index=False)

    print(f"  ✓ providers.csv ({len(providers):,} rows)")
    print(f"  ✓ members.csv ({len(members):,} rows)")
    print(f"  ✓ claims.csv ({len(claims):,} rows)")
    print(f"Output: {out.resolve()}")


if __name__ == "__main__":
    main()
