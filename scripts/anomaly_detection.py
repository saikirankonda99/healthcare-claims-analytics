"""
Detect anomalous/fraudulent claims using Isolation Forest.

Flags claims whose billed_amount, payment patterns, and provider service
frequency deviate significantly from peers in the same specialty.

Usage:
    python anomaly_detection.py --input data/raw/claims.csv \
                                --providers data/raw/providers.csv \
                                --output data/processed/flagged_claims.csv \
                                --contamination 0.02
"""
import argparse
import logging
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s  %(levelname)s  %(message)s")
log = logging.getLogger(__name__)


def engineer_features(claims, providers):
    df = claims.merge(providers, on="provider_id", how="left")

    df["service_date"] = pd.to_datetime(df["service_date"])
    df["submission_date"] = pd.to_datetime(df["submission_date"])
    df["paid_date"] = pd.to_datetime(df["paid_date"])

    df["submission_lag_days"] = (df["submission_date"] - df["service_date"]).dt.days
    df["payment_lag_days"] = (df["paid_date"] - df["submission_date"]).dt.days

    # Provider-level features
    prov_stats = df.groupby("provider_id").agg(
        claims_per_provider=("claim_id", "count"),
        avg_billed_per_provider=("billed_amount", "mean"),
    ).reset_index()
    df = df.merge(prov_stats, on="provider_id", how="left")

    # Specialty peer comparison
    peer = df.groupby("provider_specialty")["billed_amount"].mean().rename("peer_avg_billed")
    df = df.merge(peer, on="provider_specialty", how="left")
    df["billed_vs_peer_ratio"] = df["billed_amount"] / df["peer_avg_billed"].replace(0, np.nan)

    return df


def score_anomalies(df, contamination=0.02):
    feature_cols = [
        "billed_amount",
        "allowed_amount",
        "submission_lag_days",
        "payment_lag_days",
        "claims_per_provider",
        "billed_vs_peer_ratio",
    ]
    X = df[feature_cols].fillna(df[feature_cols].median())

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = IsolationForest(
        contamination=contamination,
        random_state=42,
        n_estimators=200,
        n_jobs=-1,
    )
    df["anomaly_score"] = model.fit_predict(X_scaled)
    df["anomaly_raw_score"] = -model.score_samples(X_scaled)
    df["is_anomaly"] = (df["anomaly_score"] == -1).astype(int)

    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/raw/claims.csv")
    ap.add_argument("--providers", default="data/raw/providers.csv")
    ap.add_argument("--output", default="data/processed/flagged_claims.csv")
    ap.add_argument("--contamination", type=float, default=0.02)
    args = ap.parse_args()

    log.info("Loading data...")
    claims = pd.read_csv(args.input)
    providers = pd.read_csv(args.providers)
    log.info(f"  {len(claims):,} claims, {len(providers):,} providers")

    log.info("Engineering features...")
    df = engineer_features(claims, providers)

    log.info(f"Scoring anomalies (contamination={args.contamination})...")
    df = score_anomalies(df, contamination=args.contamination)

    n_flagged = int(df["is_anomaly"].sum())
    flagged_amount = float(df.loc[df["is_anomaly"] == 1, "billed_amount"].sum())
    log.info(f"  Flagged: {n_flagged:,} claims  (${flagged_amount:,.2f})")

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    flagged = df[df["is_anomaly"] == 1].sort_values("anomaly_raw_score", ascending=False)
    flagged.to_csv(out, index=False)
    log.info(f"  Wrote {out}")


if __name__ == "__main__":
    main()
