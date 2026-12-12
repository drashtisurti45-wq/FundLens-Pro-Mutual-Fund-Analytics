import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

def fetch_nav_data(scheme_code):
    import requests
    import pandas as pd
    try:
        url = f"https://api.mfapi.in/mf/{scheme_code}"
        r = requests.get(url, timeout=20)
        data = r.json()
        nav_list = data.get("data", [])
        if not nav_list:
            return pd.DataFrame()
        df = pd.DataFrame(nav_list)
        df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y')
        df['nav'] = pd.to_numeric(df['nav'])
        df = df.sort_values('date')
        return df
    except Exception as e:
        return pd.DataFrame()
        
# ======================================
# FETCH HISTORICAL MUTUAL FUND NAV DATA
# ======================================

@st.cache_data(ttl=3600)
def fetch_nav_data(scheme_code):

    try:
        url = f"https://api.mfapi.in/mf/{scheme_code}"

        response = requests.get(url, timeout=20)
        response.raise_for_status()

        data = response.json()

        if "data" not in data or not data["data"]:
            return pd.DataFrame()

        df = pd.DataFrame(data["data"])

        # Convert API columns
        df["date"] = pd.to_datetime(
            df["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        df["nav"] = pd.to_numeric(
            df["nav"],
            errors="coerce"
        )

        # Clean and sort data
        df = df.dropna(subset=["date", "nav"])

        df = df.sort_values("date").reset_index(drop=True)

        return df[["date", "nav"]]

    except requests.exceptions.RequestException as e:
        st.error(f"Unable to connect to NAV API: {e}")
        return pd.DataFrame()

    except (ValueError, KeyError, TypeError) as e:
        st.error(f"Unable to process NAV data: {e}")
        return pd.DataFrame()

# -------------------------------
# FUNDLENS PRO - CUSTOM THEME
# -------------------------------

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #0B1220;
    color: #F8FAFC;
}

/* Main headings */
h1, h2, h3, h4, h5 {
    color: #38BDF8 !important;
    font-weight: 700 !important;
}

/* Normal text */
p, label, li, span {
    color: #F8FAFC;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #111C35;
}

[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

/* Input boxes and dropdowns */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background-color: #FFFFFF !important;
    color: #111827 !important;
    border: 1px solid #38BDF8 !important;
}

/* Dropdown text */
.stSelectbox div[data-baseweb="select"] {
    background-color: #FFFFFF;
    color: #111827;
}

/* Buttons */
.stButton > button {
    background-color: #0EA5E9;
    color: #FFFFFF !important;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #172554;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #38BDF8;
}

[data-testid="stMetricLabel"] {
    color: #BAE6FD !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #38BDF8;
    border-radius: 10px;
}

/* Links */
a {
    color: #38BDF8 !important;
}

</style>
""", unsafe_allow_html=True)


# PROFESSIONAL FUNDLENS PRO DESIGN

st.markdown("""
<style>
.stApp {
    background: #0B1220;
    color: #F8FAFC;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

h1, h2, h3 {
    color: #38BDF8 !important;
    font-weight: 700 !important;
}

p, label, li {
    color: #E2E8F0;
}

[data-testid="stSidebar"] {
    background: #111C35;
}

[data-testid="stMetric"] {
    background: #172554;
    padding: 18px;
    border: 1px solid #28466F;
    border-radius: 14px;
}

[data-testid="stMetricLabel"] {
    color: #BAE6FD !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

.stButton > button {
    background: #0284C7;
    color: white;
    border-radius: 9px;
    border: 0;
    font-weight: 600;
    padding: 0.55rem 1rem;
}

.stButton > button:hover {
    background: #0369A1;
    color: white;
    border: 1px solid #38BDF8;
}

[data-testid="stDataFrame"] {
    border: 1px solid #28466F;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

def display_fund_charts(nav_df):

    df = nav_df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    df = (
        df.dropna(subset=["date", "nav"])
          .sort_values("date")
          .drop_duplicates("date")
    )

    df["daily_return"] = df["nav"].pct_change()
    df["cumulative_return"] = (
        df["nav"] / df["nav"].iloc[0] - 1
    ) * 100

    df["running_peak"] = df["nav"].cummax()
    df["drawdown"] = (
        df["nav"] / df["running_peak"] - 1
    ) * 100

    df["rolling_volatility"] = (
        df["daily_return"]
        .rolling(30)
        .std() * np.sqrt(252) * 100
    )

    st.subheader("Historical NAV Analysis")

    # 1. NAV TREND
    fig_nav = px.line(
        df,
        x="date",
        y="nav",
        title="Historical NAV Movement",
        template="plotly_dark"
    )
    fig_nav.update_traces(line=dict(color="#38BDF8", width=2.5))
    fig_nav.update_layout(
        xaxis_title="Date",
        yaxis_title="NAV (₹)",
        hovermode="x unified"
    )
    st.plotly_chart(fig_nav, use_container_width=True)

    # 2. CUMULATIVE RETURN
    fig_return = px.area(
        df,
        x="date",
        y="cumulative_return",
        title="Cumulative Return (%)",
        template="plotly_dark"
    )
    st.plotly_chart(fig_return, use_container_width=True)

    # 3. DRAWDOWN
    fig_drawdown = px.area(
        df,
        x="date",
        y="drawdown",
        title="Historical Drawdown (%)",
        template="plotly_dark"
    )
    st.plotly_chart(fig_drawdown, use_container_width=True)

    # 4. ROLLING VOLATILITY
    fig_vol = px.line(
        df,
        x="date",
        y="rolling_volatility",
        title="30-Day Rolling Annualised Volatility (%)",
        template="plotly_dark"
    )
    st.plotly_chart(fig_vol, use_container_width=True)

    # 5. MONTHLY RETURNS HEATMAP
    monthly = (
        df.set_index("date")["nav"]
          .resample("ME")
          .last()
          .pct_change() * 100
    )

    monthly_df = monthly.dropna().rename("return").reset_index()
    monthly_df["year"] = monthly_df["date"].dt.year
    monthly_df["month"] = monthly_df["date"].dt.month

    heatmap_data = monthly_df.pivot(
        index="year",
        columns="month",
        values="return"
    )

    month_names = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
        5: "May", 6: "Jun", 7: "Jul", 8: "Aug",
        9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
    }

    heatmap_data = heatmap_data.rename(columns=month_names)

    fig_heatmap = px.imshow(
        heatmap_data,
        text_auto=".2f",
        color_continuous_scale="RdYlGn",
        title="Monthly Return Heatmap (%)",
        aspect="auto",
        template="plotly_dark"
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

    # 6. DAILY RETURN DISTRIBUTION
    returns = df["daily_return"].dropna() * 100

    fig_hist = px.histogram(
        returns,
        nbins=50,
        title="Daily Return Distribution (%)",
        template="plotly_dark"
    )
    st.plotly_chart(fig_hist, use_container_width=True)

    st.caption(
        "Volatility uses daily NAV changes annualised using 252 "
        "trading days. Mutual fund NAV observations are not necessarily "
        "available on every calendar day."
    )
    
import requests
import pandas as pd
import streamlit as st

@st.cache_data(ttl=3600)
def fetch_nav_data(scheme_code):

    try:
        url = f"https://api.mfapi.in/mf/{scheme_code}"

        response = requests.get(url, timeout=20)
        response.raise_for_status()

        result = response.json()

        if not result.get("data"):
            return pd.DataFrame()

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

        df = df.sort_values("date").reset_index(drop=True)

        return df[["date", "nav"]]

    except Exception as e:
        st.error(f"NAV data error: {e}")
        return pd.DataFrame()
nav_df = fetch_nav_data(scheme_code)

if nav_df is not None and not nav_df.empty:

    st.subheader("Historical NAV Movement")

    fig = px.line(
        nav_df,
        x="date",
        y="nav",
        title="Historical NAV Trend",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:
    st.warning("Historical NAV data is not available.")
    
nav_df = fetch_nav(scheme_code)

if nav_df is not None and not nav_df.empty:
    display_fund_charts(nav_df)
else:
    st.warning("Historical NAV data is not available.")

fig = px.treemap(
    sector_df,
    path=["sector"],
    values="weight_pct",
    color="weight_pct",
    color_continuous_scale="Blues",
    title="Mutual Fund Sector Allocation",
    template="plotly_dark"
)

st.plotly_chart(fig, use_container_width=True)

fig = px.pie(
    market_cap_df,
    names="market_cap",
    values="weight_pct",
    hole=0.55,
    title="Market Capitalization Allocation",
    template="plotly_dark"
)

fig.update_traces(textinfo="label+percent")
st.plotly_chart(fig, use_container_width=True)

st.title("Risk–Return Analysis")

fig = px.scatter(
    risk_df,
    x="volatility",
    y="cagr",
    color="sharpe",
    size="volatility",
    hover_name="scheme_name",
    color_continuous_scale="Viridis",
    title="Mutual Fund Risk vs Return",
    labels={
        "volatility": "Annualised Risk (%)",
        "cagr": "CAGR (%)",
        "sharpe": "Sharpe Ratio"
    },
    template="plotly_dark"
)

st.plotly_chart(fig, use_container_width=True)


st.title("Portfolio Correlation Analysis")

fig = px.imshow(
    correlation_df,
    text_auto=".2f",
    color_continuous_scale="RdBu_r",
    zmin=-1,
    zmax=1,
    aspect="auto",
    title="Mutual Fund Correlation Heatmap",
    template="plotly_dark"
)

st.plotly_chart(fig, use_container_width=True)


pages = [
    "Home Dashboard",
    "Fund Explorer",
    "Performance Analysis",
    "Fund Comparison",
    "SIP Calculator",
    "Lump Sum Calculator",
    "Step-Up SIP Calculator",
    "Portfolio Analysis",
    "Market Capitalization Analysis",
    "Sector Allocation Analysis",
    "Risk-Return Analysis",
    "Portfolio Correlation",
    "AUM Analysis",
    "Financial Learning Hub"
]

page = st.sidebar.radio(
    "Select Module",
    pages
)
# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="FundLens Pro",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

API = "https://api.mfapi.in/mf"

# =====================================================
# 2. CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>

.stApp {
    background-color: #101827;
    color: #FFFFFF;
}

[data-testid="stSidebar"] {
    background-color: #172235;
}

[data-testid="stMetric"] {
    background-color: #1D2B40;
    padding: 17px;
    border-radius: 12px;
    border: 1px solid #30445C;
}

h1, h2, h3 {
    color: #FFFFFF;
}

.stButton button {
    background-color: #16A34A;
    color: white;
    border-radius: 8px;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. API FUNCTIONS
# =====================================================

@st.cache_data(ttl=900)
def search_funds(query):

    response = requests.get(
        f"{API}/search",
        params={"q": query},
        timeout=30
    )

    response.raise_for_status()

    return response.json()


@st.cache_data(ttl=900)
def get_fund_history(code):

    response = requests.get(
        f"{API}/{code}",
        timeout=45
    )

    response.raise_for_status()

    result = response.json()

    if result.get("status") == "ERROR":
        raise ValueError("Scheme data unavailable")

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

    df = df.sort_values("date").reset_index(drop=True)

    if df.empty:
        raise ValueError("No valid NAV records found")

    return result.get("meta", {}), df


@st.cache_data(ttl=900)
def get_latest_nav(code):

    response = requests.get(
        f"{API}/{code}/latest",
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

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

    df = df.dropna()

    if df.empty:
        raise ValueError("Latest NAV unavailable")

    return df.iloc[0]


# =====================================================
# 4. FINANCIAL METRICS
# =====================================================

def calculate_metrics(df, risk_free_rate=0.06):

    df = df.sort_values("date").copy()

    nav = df["nav"].astype(float)

    returns = nav.pct_change().dropna()

    if len(returns) < 2:
        return None

    days = (
        df["date"].iloc[-1] -
        df["date"].iloc[0]
    ).days

    absolute_return = (
        nav.iloc[-1] / nav.iloc[0] - 1
    ) * 100

    cagr = (
        ((nav.iloc[-1] / nav.iloc[0]) **
         (365.25 / days) - 1) * 100
        if days > 0 else np.nan
    )

    volatility = returns.std() * np.sqrt(252) * 100

    daily_rf = (
        (1 + risk_free_rate) ** (1 / 252) - 1
    )

    excess = returns - daily_rf

    sharpe = (
        excess.mean() / returns.std() * np.sqrt(252)
        if returns.std() > 0 else np.nan
    )

    downside = np.minimum(excess, 0)

    downside_deviation = np.sqrt(
        np.mean(downside ** 2)
    )

    sortino = (
        excess.mean() / downside_deviation * np.sqrt(252)
        if downside_deviation > 0 else np.nan
    )

    wealth = (1 + returns).cumprod()

    drawdown = (
        wealth / wealth.cummax() - 1
    )

    max_drawdown = drawdown.min() * 100

    return {
        "Absolute Return (%)": absolute_return,
        "CAGR (%)": cagr,
        "Volatility (%)": volatility,
        "Sharpe Ratio": sharpe,
        "Sortino Ratio": sortino,
        "Maximum Drawdown (%)": max_drawdown
    }


def filter_period(df, period):

    if period == "All Available":
        return df.copy()

    years = {
        "1 Year": 1,
        "3 Years": 3,
        "5 Years": 5
    }[period]

    cutoff = (
        df["date"].max() -
        pd.Timedelta(days=365.25 * years)
    )

    return df[df["date"] >= cutoff].copy()


def rupees(value):

    return f"₹{value:,.2f}"


# =====================================================
# 5. SIP CALCULATOR
# =====================================================

def sip_calculator(monthly, annual_rate, years):

    months = years * 12

    rate = annual_rate / 100 / 12

    if rate == 0:
        return monthly * months

    return monthly * (
        ((1 + rate) ** months - 1) / rate
    ) * (1 + rate)


# =====================================================
# 6. LUMP SUM CALCULATOR
# =====================================================

def lumpsum_calculator(amount, annual_rate, years):

    return amount * (
        1 + annual_rate / 100
    ) ** years


# =====================================================
# 7. STEP UP SIP CALCULATOR
# =====================================================

def stepup_calculator(
    monthly,
    annual_rate,
    years,
    stepup
):

    rate = annual_rate / 100 / 12

    total = 0

    for year in range(years):

        payment = (
            monthly * (1 + stepup / 100) ** year
        )

        for month in range(12):

            remaining = (
                years * 12 -
                (year * 12 + month)
            )

            total += payment * (
                (1 + rate) ** remaining
            )

    return total


# =====================================================
# 8. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("📈 FundLens Pro")

st.sidebar.caption(
    "Mutual Fund Intelligence Platform"
)

page = st.sidebar.radio(
    "Select Module",
    [
        "Home Dashboard",
        "Fund Explorer",
        "Performance Analysis",
        "Fund Comparison",
        "SIP Calculator",
        "Lump Sum Calculator",
        "Step-Up SIP Calculator",
        "Portfolio Analysis",
        "Financial Learning Hub"
    ]
)

if st.sidebar.button("Refresh All API Data"):

    search_funds.clear()
    get_fund_history.clear()
    get_latest_nav.clear()

    st.rerun()

st.sidebar.divider()

st.sidebar.caption(
    "Data: MFAPI.in | Latest published NAV"
)


# =====================================================
# 9. HEADER
# =====================================================

st.title("📈 FundLens Pro")

st.markdown(
    "### Mutual Fund Analytics & Investment Dashboard"
)

st.caption(
    "Analyze performance | Measure risk | Plan investments"
)

st.divider()


# =====================================================
# 10. HOME DASHBOARD
# =====================================================

if page == "Home Dashboard":

    st.subheader("Welcome to FundLens Pro")

    st.write(
        "Explore Indian mutual funds using historical "
        "NAV data and interactive financial analytics."
    )

    query = st.text_input(
        "Search mutual fund",
        placeholder="Example: HDFC, SBI, ICICI"
    )

    if query:

        try:

            funds = search_funds(query)

            if funds:

                fund_df = pd.DataFrame(funds)

                fund_df["schemeName"] = (
                    fund_df["schemeName"].fillna("Unknown")
                )

                options = {
                    f"{row.schemeName} ({row.schemeCode})":
                    int(row.schemeCode)
                    for row in fund_df.itertuples()
                }

                selected = st.selectbox(
                    "Select scheme",
                    list(options.keys())
                )

                code = options[selected]

                meta, history = get_fund_history(code)

                latest = get_latest_nav(code)

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Latest Available NAV",
                    rupees(latest["nav"])
                )

                col2.metric(
                    "NAV Date",
                    str(latest["date"].date())
                )

                col3.metric(
                    "Historical Records",
                    len(history)
                )

                st.write(
                    "**Fund House:**",
                    meta.get("fund_house", "Not available")
                )

                st.write(
                    "**Scheme Category:**",
                    meta.get("scheme_category", "Not available")
                )

                fig = px.line(
                    history,
                    x="date",
                    y="nav",
                    title="Historical NAV Movement"
                )

                fig.update_layout(
                    template="plotly_dark",
                    xaxis_title="Date",
                    yaxis_title="NAV (₹)"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.warning("No matching funds found.")

        except Exception as error:

            st.error(f"API Error: {error}")

    st.markdown("### Platform Features")

    c1, c2, c3 = st.columns(3)

    c1.metric("Analysis Modules", "9")
    c2.metric("Risk Metrics", "6")
    c3.metric("Calculators", "3")

    st.info(
        "NAV values are the latest available published values, "
        "not intraday trading prices."
    )


# =====================================================
# 11. FUND EXPLORER
# =====================================================

elif page == "Fund Explorer":

    st.subheader("🔎 Mutual Fund Explorer")

    query = st.text_input(
        "Enter AMC or fund name",
        "HDFC"
    )

    if query:

        try:

            funds = search_funds(query)

            if funds:

                options = {
                    f"{f['schemeName']} ({f['schemeCode']})":
                    int(f["schemeCode"])
                    for f in funds
                }

                selected = st.selectbox(
                    "Select mutual fund",
                    list(options.keys())
                )

                code = options[selected]

                meta, df = get_fund_history(code)

                latest = get_latest_nav(code)

                st.markdown("### Scheme Details")

                st.write(
                    "Fund House:",
                    meta.get("fund_house")
                )

                st.write(
                    "Category:",
                    meta.get("scheme_category")
                )

                st.write(
                    "Scheme Type:",
                    meta.get("scheme_type")
                )

                st.metric(
                    "Latest NAV",
                    rupees(latest["nav"]),
                    str(latest["date"].date())
                )

                fig = px.line(
                    df,
                    x="date",
                    y="nav",
                    title="NAV History"
                )

                fig.update_layout(template="plotly_dark")

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.download_button(
                    "Download NAV CSV",
                    df.to_csv(index=False),
                    f"NAV_{code}.csv",
                    "text/csv"
                )

        except Exception as error:

            st.error(str(error))


# =====================================================
# 12. PERFORMANCE ANALYSIS
# =====================================================

elif page == "Performance Analysis":

    st.subheader("📊 Fund Performance Analysis")

    query = st.text_input(
        "Search fund",
        "SBI"
    )

    if query:

        try:

            funds = search_funds(query)

            options = {
                f"{f['schemeName']} ({f['schemeCode']})":
                int(f["schemeCode"])
                for f in funds
            }

            selected = st.selectbox(
                "Choose scheme",
                list(options.keys())
            )

            code = options[selected]

            meta, df = get_fund_history(code)

            period = st.selectbox(
                "Select analysis period",
                [
                    "1 Year",
                    "3 Years",
                    "5 Years",
                    "All Available"
                ]
            )

            risk_free = st.number_input(
                "Annual risk-free rate (%)",
                min_value=0.0,
                max_value=20.0,
                value=6.0
            )

            filtered = filter_period(df, period)

            if len(filtered) < 2:

                st.warning(
                    "Insufficient data for this period."
                )

            else:

                metrics = calculate_metrics(
                    filtered,
                    risk_free / 100
                )

                st.markdown("### Financial Performance")

                cols = st.columns(3)

                for i, (key, value) in enumerate(
                    metrics.items()
                ):

                    with cols[i % 3]:

                        st.metric(
                            key,
                            f"{value:.2f}"
                        )

                filtered["Daily Return (%)"] = (
                    filtered["nav"].pct_change() * 100
                )

                fig = px.line(
                    filtered,
                    x="date",
                    y="nav",
                    title="Historical NAV Performance"
                )

                fig.update_layout(template="plotly_dark")

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.download_button(
                    "Download Financial Analysis",
                    pd.DataFrame(
                        list(metrics.items()),
                        columns=["Metric", "Value"]
                    ).to_csv(index=False),
                    "financial_analysis.csv",
                    "text/csv"
                )

        except Exception as error:

            st.error(str(error))


# =====================================================
# 13. FUND COMPARISON
# =====================================================

elif page == "Fund Comparison":

    st.subheader("⚖️ Mutual Fund Comparison")

    query = st.text_input(
        "Search funds",
        "HDFC"
    )

    if query:

        try:

            funds = search_funds(query)

            options = {
                f"{f['schemeName']} ({f['schemeCode']})":
                int(f["schemeCode"])
                for f in funds
            }

            selected = st.multiselect(
                "Select 2 to 4 schemes",
                list(options.keys()),
                max_selections=4
            )

            period = st.selectbox(
                "Comparison period",
                ["1 Year", "3 Years", "5 Years", "All Available"]
            )

            if len(selected) >= 2:

                results = []

                for name in selected:

                    code = options[name]

                    meta, df = get_fund_history(code)

                    filtered = filter_period(df, period)

                    if len(filtered) < 2:
                        continue

                    metrics = calculate_metrics(filtered)

                    results.append({
                        "Fund": name,
                        **metrics
                    })

                if len(results) >= 2:

                    result_df = pd.DataFrame(results)

                    st.dataframe(
                        result_df,
                        use_container_width=True
                    )

                    chart_df = result_df.melt(
                        id_vars="Fund",
                        value_vars=[
                            "CAGR (%)",
                            "Volatility (%)"
                        ],
                        var_name="Metric",
                        value_name="Value"
                    )

                    fig = px.bar(
                        chart_df,
                        x="Fund",
                        y="Value",
                        color="Metric",
                        barmode="group",
                        title="Risk and Return Comparison"
                    )

                    fig.update_layout(template="plotly_dark")

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    st.download_button(
                        "Download Comparison",
                        result_df.to_csv(index=False),
                        "fund_comparison.csv",
                        "text/csv"
                    )

                else:

                    st.warning(
                        "Choose funds with sufficient NAV history."
                    )

        except Exception as error:

            st.error(str(error))


# =====================================================
# 14. SIP CALCULATOR
# =====================================================

elif page == "SIP Calculator":

    st.subheader("💰 SIP Calculator")

    monthly = st.number_input(
        "Monthly investment (₹)",
        min_value=100,
        value=5000,
        step=500
    )

    rate = st.slider(
        "Expected annual return (%)",
        0.0, 30.0, 12.0
    )

    years = st.slider(
        "Investment period",
        1, 40, 10
    )

    future = sip_calculator(
        monthly,
        rate,
        years
    )

    invested = monthly * years * 12

    gain = future - invested

    c1, c2, c3 = st.columns(3)

    c1.metric("Invested", rupees(invested))

    c2.metric("Estimated Value", rupees(future))

    c3.metric("Estimated Gain", rupees(gain))

    fig = px.pie(
        pd.DataFrame({
            "Category": ["Invested", "Estimated Gain"],
            "Amount": [invested, gain]
        }),
        names="Category",
        values="Amount",
        hole=0.45,
        title="Investment Breakdown"
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# 15. LUMP SUM CALCULATOR
# =====================================================

elif page == "Lump Sum Calculator":

    st.subheader("💵 Lump Sum Calculator")

    amount = st.number_input(
        "Investment amount (₹)",
        min_value=1000,
        value=100000
    )

    rate = st.slider(
        "Expected annual return (%)",
        0.0, 30.0, 12.0
    )

    years = st.slider(
        "Investment duration",
        1, 40, 10
    )

    future = lumpsum_calculator(
        amount,
        rate,
        years
    )

    st.metric(
        "Estimated Future Value",
        rupees(future)
    )

    st.metric(
        "Estimated Gain",
        rupees(future - amount)
    )


# =====================================================
# 16. STEP-UP SIP CALCULATOR
# =====================================================

elif page == "Step-Up SIP Calculator":

    st.subheader("📈 Step-Up SIP Calculator")

    monthly = st.number_input(
        "Starting monthly SIP (₹)",
        min_value=500,
        value=5000
    )

    rate = st.slider(
        "Expected annual return (%)",
        0.0, 30.0, 12.0
    )

    years = st.slider(
        "Investment period",
        1, 40, 15
    )

    stepup = st.slider(
        "Annual SIP increase (%)",
        0, 30, 10
    )

    future = stepup_calculator(
        monthly,
        rate,
        years,
        stepup
    )

    invested = sum(
        monthly * (1 + stepup / 100) ** y * 12
        for y in range(years)
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Investment", rupees(invested))

    c2.metric("Estimated Value", rupees(future))

    c3.metric("Estimated Gain", rupees(future - invested))


# =====================================================
# 17. PORTFOLIO ANALYSIS
# =====================================================

elif page == "Portfolio Analysis":

    st.subheader("📂 Mutual Fund Portfolio Analysis")

    st.write(
        "Upload a CSV or Excel file or enter sample investments."
    )

    st.info(
        "Required columns: Fund, SchemeCode, Units, PurchaseNAV"
    )

    uploaded = st.file_uploader(
        "Upload Portfolio CSV or Excel",
        type=["csv", "xlsx"]
    )

    if uploaded is not None:

        if uploaded.name.endswith(".csv"):
            portfolio = pd.read_csv(uploaded)
        else:
            portfolio = pd.read_excel(uploaded)

    else:

        portfolio = pd.DataFrame({
            "Fund": ["Fund A", "Fund B"],
            "SchemeCode": [125497, 119551],
            "Units": [100, 200],
            "PurchaseNAV": [100, 50]
        })

        st.caption(
            "Sample values are for demonstration only. "
            "Replace them with actual scheme codes and holdings."
        )

    required = [
        "Fund",
        "SchemeCode",
        "Units",
        "PurchaseNAV"
    ]

    if all(col in portfolio.columns for col in required):

        try:

            portfolio["SchemeCode"] = pd.to_numeric(
                portfolio["SchemeCode"],
                errors="raise"
            ).astype(int)

            portfolio["Units"] = pd.to_numeric(
                portfolio["Units"],
                errors="raise"
            )

            portfolio["PurchaseNAV"] = pd.to_numeric(
                portfolio["PurchaseNAV"],
                errors="raise"
            )

            if (
                portfolio["Units"].le(0).any()
                or portfolio["PurchaseNAV"].le(0).any()
            ):
                raise ValueError(
                    "Units and PurchaseNAV must be positive."
                )

            if portfolio.empty:
                raise ValueError("Portfolio is empty.")

            if st.button("Calculate Live Portfolio Value"):

                valuations = []

                for _, row in portfolio.iterrows():

                    latest = get_latest_nav(
                        int(row["SchemeCode"])
                    )

                    current_nav = float(latest["nav"])

                    invested = (
                        row["Units"] *
                        row["PurchaseNAV"]
                    )

                    current = (
                        row["Units"] *
                        current_nav
                    )

                    valuations.append({
                        "Fund": row["Fund"],
                        "SchemeCode": row["SchemeCode"],
                        "Units": row["Units"],
                        "PurchaseNAV": row["PurchaseNAV"],
                        "LatestNAV": current_nav,
                        "Invested": invested,
                        "CurrentValue": current,
                        "GainLoss": current - invested,
                        "NAVDate": str(latest["date"].date())
                    })

                result = pd.DataFrame(valuations)

                total_invested = result["Invested"].sum()

                total_current = result["CurrentValue"].sum()

                total_gain = total_current - total_invested

                returns = (
                    total_gain / total_invested * 100
                    if total_invested > 0 else 0
                )

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Invested Amount",
                    rupees(total_invested)
                )

                c2.metric(
                    "Current Value",
                    rupees(total_current)
                )

                c3.metric(
                    "Portfolio Gain/Loss",
                    f"{rupees(total_gain)} ({returns:.2f}%)"
                )

                result["Weight (%)"] = (
                    result["CurrentValue"] /
                    total_current * 100
                )

                fig = px.pie(
                    result,
                    names="Fund",
                    values="CurrentValue",
                    hole=0.45,
                    title="Current Portfolio Allocation"
                )

                fig.update_layout(template="plotly_dark")

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.dataframe(
                    result,
                    use_container_width=True
                )

                st.download_button(
                    "Download Portfolio Excel",
                    result.to_csv(index=False),
                    "live_portfolio_report.csv",
                    "text/csv"
                )

        except Exception as error:

            st.error(f"Portfolio error: {error}")

    else:

        st.error(
            "Incorrect file format. Please provide all required columns."
        )


# =====================================================
# 18. FINANCIAL LEARNING HUB
# =====================================================

elif page == "Financial Learning Hub":

    st.subheader("📚 Mutual Fund Learning Hub")

    topics = {
        "NAV": "Net Asset Value is the per-unit value of a mutual fund.",

        "CAGR": "CAGR measures annual compounded growth.",

        "SIP": "SIP allows investors to invest a fixed amount regularly.",

        "Sharpe Ratio": "Measures excess return per unit of total risk.",

        "Sortino Ratio": "Measures excess return per unit of downside risk.",

        "Standard Deviation": "Measures the fluctuation in investment returns.",

        "AUM": "Assets Under Management is the total asset value managed by a fund.",

        "Expense Ratio": "Annual operating expenses expressed as a percentage of assets.",

        "Beta": "Measures sensitivity to benchmark movements.",

        "Alpha": "Measures performance relative to a benchmark or risk model.",

        "Maximum Drawdown": "Measures the largest peak-to-trough decline.",

        "XIRR": "Calculates returns using actual investment cash-flow dates.",

        "Tracking Error": "Measures the difference between fund and benchmark returns.",

        "Exit Load": "A fee that may apply when mutual fund units are redeemed."
    }

    topic = st.selectbox(
        "Choose a financial concept",
        list(topics.keys())
    )

    st.info(topics[topic])

    st.warning(
        "Mutual fund investments are subject to market risks. "
        "Historical performance does not guarantee future returns. "
        "All calculator projections are hypothetical."
    )


# =====================================================
# 19. FOOTER
# =====================================================

st.divider()

st.caption(
    "FundLens Pro | Financial Analytics Project | "
    "Data Source: MFAPI.in"
)

st.caption(
    "Educational use only. Not investment advice."
)
