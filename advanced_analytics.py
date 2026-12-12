
import pandas as pd
import numpy as np
import requests
import plotly.express as px

API = "https://api.mfapi.in/mf"


# =====================================================
# 1. HISTORICAL NAV API
# =====================================================

def fetch_nav(scheme_code):

    response = requests.get(
        f"{API}/{int(scheme_code)}",
        timeout=45
    )

    response.raise_for_status()

    result = response.json()

    if result.get("status") == "ERROR":
        raise ValueError("NAV data unavailable")

    df = pd.DataFrame(result["data"])

    df["date"] = pd.to_datetime(
        df["date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    df["nav"] = pd.to_numeric(
        df["nav"],
        errors="coerce"
    )

    df = df.dropna(subset=["date", "nav"])

    df = df[df["nav"] > 0]

    df = df.sort_values("date")

    df = df.drop_duplicates(
        subset=["date"],
        keep="last"
    )

    return df.reset_index(drop=True)


# =====================================================
# 2. FINANCIAL RISK AND RETURN METRICS
# =====================================================

def calculate_risk_return(df):

    df = df.sort_values("date")

    nav = df["nav"].astype(float)

    daily_returns = nav.pct_change().dropna()

    if len(daily_returns) < 2:
        return None

    days = (
        df["date"].iloc[-1] -
        df["date"].iloc[0]
    ).days

    cagr = np.nan

    if days > 0 and nav.iloc[0] > 0:

        cagr = (
            (nav.iloc[-1] / nav.iloc[0])
            ** (365.25 / days) - 1
        ) * 100

    volatility = (
        daily_returns.std() *
        np.sqrt(252) * 100
    )

    daily_rf = (1.06 ** (1 / 252)) - 1

    sharpe = np.nan

    if daily_returns.std() > 0:

        sharpe = (
            (daily_returns.mean() - daily_rf)
            / daily_returns.std()
        ) * np.sqrt(252)

    downside = np.minimum(
        daily_returns - daily_rf,
        0
    )

    downside_deviation = np.sqrt(
        np.mean(downside ** 2)
    )

    sortino = np.nan

    if downside_deviation > 0:

        sortino = (
            (daily_returns.mean() - daily_rf)
            / downside_deviation
        ) * np.sqrt(252)

    wealth = (1 + daily_returns).cumprod()

    drawdown = (
        wealth / wealth.cummax() - 1
    )

    max_drawdown = drawdown.min() * 100

    return {
        "CAGR (%)": cagr,
        "Volatility (%)": volatility,
        "Sharpe Ratio": sharpe,
        "Sortino Ratio": sortino,
        "Maximum Drawdown (%)": max_drawdown
    }


# =====================================================
# 3. MARKET CAPITALIZATION ANALYSIS
# =====================================================

def market_cap_analysis(df):

    required = [
        "scheme_code",
        "security",
        "sector",
        "market_cap",
        "weight_pct"
    ]

    if not all(c in df.columns for c in required):
        raise ValueError("Incorrect market-sector columns")

    data = df.copy()

    data["weight_pct"] = pd.to_numeric(
        data["weight_pct"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["scheme_code", "market_cap", "weight_pct"]
    )

    data["market_cap"] = (
        data["market_cap"].astype(str).str.strip().str.title()
    )

    valid = [
        "Large Cap",
        "Mid Cap",
        "Small Cap",
        "Other"
    ]

    if not data["market_cap"].isin(valid).all():
        raise ValueError(
            "Use Large Cap, Mid Cap, Small Cap or Other."
        )

    if (
        data["weight_pct"].lt(0).any()
        or data["weight_pct"].gt(100).any()
    ):
        raise ValueError("Weights must be between 0 and 100.")

    grouped = (
        data.groupby(
            ["scheme_code", "market_cap"]
        )["weight_pct"]
        .sum()
        .reset_index()
    )

    return grouped


# =====================================================
# 4. SECTOR ALLOCATION ANALYSIS
# =====================================================

def sector_analysis(df):

    required = [
        "scheme_code",
        "sector",
        "weight_pct"
    ]

    if not all(c in df.columns for c in required):
        raise ValueError("Required sector columns missing")

    data = df.copy()

    data["weight_pct"] = pd.to_numeric(
        data["weight_pct"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["scheme_code", "sector", "weight_pct"]
    )

    if (
        data["weight_pct"].lt(0).any()
        or data["weight_pct"].gt(100).any()
    ):
        raise ValueError("Weights must be between 0 and 100.")

    grouped = (
        data.groupby(
            ["scheme_code", "sector"]
        )["weight_pct"]
        .sum()
        .reset_index()
    )

    return grouped


# =====================================================
# 5. AUM ANALYSIS
# =====================================================

def aum_analysis(df):

    required = [
        "scheme_code",
        "scheme_name",
        "date",
        "aum_crore"
    ]

    if not all(c in df.columns for c in required):
        raise ValueError("Incorrect AUM file columns")

    data = df.copy()

    data["scheme_code"] = pd.to_numeric(
        data["scheme_code"],
        errors="coerce"
    )

    data["aum_crore"] = pd.to_numeric(
        data["aum_crore"],
        errors="coerce"
    )

    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    data = data.dropna(
        subset=[
            "scheme_code",
            "date",
            "aum_crore"
        ]
    )

    if data["aum_crore"].lt(0).any():
        raise ValueError("AUM cannot be negative.")

    data = data.sort_values("date")

    return data


# =====================================================
# 6. RISK-RETURN SCATTER DATA
# =====================================================

def risk_return_dataset(schemes):

    results = []

    for code, name in schemes.items():

        try:

            df = fetch_nav(code)

            metrics = calculate_risk_return(df)

            if metrics is None:
                continue

            results.append({
                "Fund": name,
                "Scheme Code": int(code),
                **metrics
            })

        except Exception as error:

            print(f"Skipping {name}: {error}")

    return pd.DataFrame(results)


# =====================================================
# 7. PORTFOLIO CORRELATION
# =====================================================

def portfolio_correlation(schemes):

    return_frames = []

    for code, name in schemes.items():

        df = fetch_nav(code)

        series = (
            df.set_index("date")["nav"]
            .sort_index()
            .pct_change()
            .rename(name)
        )

        return_frames.append(series)

    if len(return_frames) < 2:
        raise ValueError("Select at least two schemes.")

    returns = pd.concat(
        return_frames,
        axis=1,
        join="inner"
    )

    returns = returns.dropna()

    if len(returns) < 30:
        raise ValueError(
            "Not enough common daily observations."
        )

    correlation = returns.corr()

    return correlation, returns


# =====================================================
# 8. VALIDATE HOLDING WEIGHTS
# =====================================================

def validate_weights(df):

    totals = (
        df.groupby("scheme_code")["weight_pct"]
        .sum()
    )

    return pd.DataFrame({
        "scheme_code": totals.index,
        "Total Weight (%)": totals.values,
        "Validation": np.where(
            np.isclose(totals.values, 100, atol=0.5),
            "Valid",
            "Check factsheet weights"
        )
    })
