import numpy as np
import pandas as pd


def generate_well_dataset(n_days: int = 180, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2025-06-01", periods=n_days, freq="D")
    wells = [
        ("W-01", "Rub-Al-Khali North", "ESP", 1450.0, 2200.0, 18500.0),
        ("W-02", "Rub-Al-Khali North", "Gas Lift", 1280.0, 2050.0, 16200.0),
        ("W-03", "Rub-Al-Khali North", "ESP", 980.0, 1750.0, 15000.0),
        ("W-04", "Rub-Al-Khali North", "Rod Pump", 620.0, 1200.0, 9800.0),
        ("W-05", "Al-Dafra Field", "Gas Lift", 1520.0, 2400.0, 21000.0),
        ("W-06", "Al-Dafra Field", "ESP", 1190.0, 1980.0, 17400.0),
        ("W-07", "Al-Dafra Field", "Gas Lift", 860.0, 1600.0, 12500.0),
        ("W-08", "Al-Dafra Field", "Rod Pump", 540.0, 1100.0, 8900.0),
        ("W-09", "Zakum West", "ESP", 1680.0, 2650.0, 24000.0),
        ("W-10", "Zakum West", "Gas Lift", 1120.0, 1900.0, 15600.0),
        ("W-11", "Zakum West", "ESP", 790.0, 1500.0, 11800.0),
        ("W-12", "Zakum West", "Rod Pump", 490.0, 980.0, 8100.0),
    ]
    rows = []
    for day_idx, dt in enumerate(dates):
        decline = np.exp(-0.0018 * day_idx)
        season = 1.0 + 0.04 * np.sin(2 * np.pi * day_idx / 30.0)
        for wid, field, lift, q0, thp, opex in wells:
            wo = rng.random() < 0.03
            up_hrs = float(rng.uniform(2.0, 10.0)) if wo else float(rng.uniform(22.5, 24.0))
            gross = max(0.0, q0 * decline * season * (up_hrs / 24.0) * rng.normal(1.0, 0.05))
            wc = float(np.clip(22.0 + 0.05 * day_idx + rng.normal(0.0, 2.5), 5.0, 85.0))
            oil = gross * (1.0 - wc / 100.0)
            psi = max(120.0, thp * (0.92 + 0.08 * decline) + rng.normal(0.0, 45.0))
            wo_cost = float(rng.uniform(18000.0, 55000.0)) if wo else 0.0
            rows.append({
                "date": dt, "well_id": wid, "field": field, "lift_method": lift,
                "uptime_hours": round(up_hrs, 1), "gross_bopd": round(gross, 1),
                "oil_bopd": round(oil, 1), "water_cut_pct": round(wc, 1),
                "tubing_head_psi": round(psi, 1),
                "opex_usd": round(opex * rng.normal(1.0, 0.06) + wo_cost, 2),
                "workover_flag": int(wo),
            })
    df = pd.DataFrame(rows)
    df.loc[rng.choice(len(df), size=40, replace=False), "tubing_head_psi"] = np.nan
    df.loc[rng.choice(len(df), size=25, replace=False), "water_cut_pct"] = np.nan
    anom = rng.choice(len(df), size=6, replace=False)
    df.loc[anom[:3], "opex_usd"] = df.loc[anom[:3], "opex_usd"] * 3.8
    df.loc[anom[3:], "oil_bopd"] = df.loc[anom[3:], "oil_bopd"] * 0.25
    return pd.concat([df, df.iloc[:5]], ignore_index=True)