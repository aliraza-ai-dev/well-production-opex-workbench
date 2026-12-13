import numpy as np
import pandas as pd


def audit_and_clean_wells(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    audit = {
        "raw_rows": int(len(raw_df)),
        "duplicate_rows_removed": int(raw_df.duplicated().sum()),
        "missing_psi_before": int(raw_df["tubing_head_psi"].isna().sum()),
        "missing_wc_before": int(raw_df["water_cut_pct"].isna().sum()),
    }
    df = (
        raw_df.drop_duplicates()
        .assign(date=lambda d: pd.to_datetime(d["date"]))
        .sort_values(["well_id", "date"])
        .reset_index(drop=True)
    )
    for col in ["water_cut_pct", "tubing_head_psi"]:
        med = df.groupby("well_id")[col].transform("median")
        df[col] = df[col].fillna(med).fillna(df[col].median()).round(1)
    df["oil_bopd"] = (df["gross_bopd"] * (1.0 - df["water_cut_pct"] / 100.0)).round(1)
    rate = np.where(df["oil_bopd"] > 10.0, df["opex_usd"] / df["oil_bopd"], np.nan)
    df["opex_per_bbl"] = pd.Series(rate, index=df.index).fillna(np.nanmedian(rate)).round(2)
    q1, q3 = df["opex_per_bbl"].quantile(0.25), df["opex_per_bbl"].quantile(0.75)
    fence = q3 + 1.5 * (q3 - q1)
    df["opex_anomaly"] = df["opex_per_bbl"] > fence
    audit.update({"clean_rows": int(len(df)), "opex_upper_fence": round(float(fence), 2), "anomaly_count": int(df["opex_anomaly"].sum())})
    return df, audit


def build_well_summary(df: pd.DataFrame) -> pd.DataFrame:
    s = (
        df.groupby(["well_id", "field", "lift_method"], as_index=False)
        .agg(
            avg_oil_bopd=("oil_bopd", "mean"),
            total_oil_bbl=("oil_bopd", "sum"),
            avg_water_cut_pct=("water_cut_pct", "mean"),
            avg_uptime_hrs=("uptime_hours", "mean"),
            total_opex_usd=("opex_usd", "sum"),
            avg_opex_per_bbl=("opex_per_bbl", "mean"),
            workover_days=("workover_flag", "sum"),
            anomaly_days=("opex_anomaly", "sum"),
        )
        .sort_values("avg_opex_per_bbl", ascending=False)
        .reset_index(drop=True)
    )
    for c in ["avg_oil_bopd", "total_oil_bbl", "avg_water_cut_pct", "avg_uptime_hrs", "total_opex_usd", "avg_opex_per_bbl"]:
        s[c] = s[c].round(2)
    return s


def build_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.assign(month=lambda d: d["date"].dt.to_period("M").dt.to_timestamp())
        .groupby("month", as_index=False)
        .agg(avg_oil_bopd=("oil_bopd", "mean"), avg_opex_per_bbl=("opex_per_bbl", "mean"), workover_events=("workover_flag", "sum"))
        .sort_values("month")
    )