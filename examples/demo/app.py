import streamlit as st

import numpy as np
import pandas as pd

st.set_page_config(page_title="Acme Revenue Review", page_icon="📊", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    rng = np.random.default_rng(7)
    days = pd.date_range("2026-07-01", "2026-12-10", freq="D")
    regions = ["North America", "EMEA", "APAC", "LATAM"]
    frames = []
    for i, region in enumerate(regions):
        trend = np.linspace(40 - i * 8, 55 - i * 7, len(days))
        weekly = 6 * np.sin(np.arange(len(days)) * 2 * np.pi / 7)
        noise = rng.normal(0, 3, len(days))
        frames.append(pd.DataFrame({"date": days, "region": region, "revenue_k": (trend + weekly + noise).round(1)}))
    df = pd.concat(frames)
    df["orders"] = (df["revenue_k"] * rng.uniform(9, 11, len(df))).astype(int)
    return df


df = load_data()

# ---------- sidebar ----------
with st.sidebar:
    st.header("Filters")
    regions = st.multiselect("Regions", df["region"].unique(), default=list(df["region"].unique()))
    window = st.segmented_control("Window", ["30D", "90D", "All"], default="90D")
    smooth = st.slider("Smoothing (days)", 1, 14, 7)
    show_targets = st.toggle("Show targets", value=True)
    st.divider()
    st.caption("Data refreshed nightly from the finance warehouse.")

days = {"30D": 30, "90D": 90}.get(window or "All")
view = df[df["region"].isin(regions)]
if days:
    view = view[view["date"] > view["date"].max() - pd.Timedelta(days=days)]

# ---------- header ----------
st.title("Q4 Revenue Review")
st.markdown(
    "This dashboard tracks daily revenue and orders across our four regions. "
    "Use the filters on the left to change the regions and time window. "
    "Numbers are in thousands of dollars and exclude refunds."
)

# ---------- KPIs ----------
daily = view.groupby("date")[["revenue_k", "orders"]].sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"${daily['revenue_k'].sum() / 1000:,.1f}M", "4.2%")
c2.metric("Orders", f"{daily['orders'].sum():,}", "1.8%")
c3.metric("Avg order", f"${daily['revenue_k'].sum() * 1000 / max(daily['orders'].sum(), 1):,.0f}")
c4.metric("Active regions", len(regions))

st.info("Q4 forecast was updated on Dec 8 to include the EMEA price change.")

# ---------- tabs ----------
trend_tab, regions_tab, data_tab = st.tabs(["Trend", "By region", "Data"])

with trend_tab:
    st.subheader("Daily revenue")
    smoothed = daily["revenue_k"].rolling(smooth, min_periods=1).mean().rename("revenue")
    chart = smoothed.to_frame()
    if show_targets:
        chart["target"] = np.linspace(smoothed.iloc[0], smoothed.iloc[0] * 1.15, len(chart))
    st.line_chart(chart)

    left, right = st.columns(2)
    with left:
        st.subheader("Orders per day")
        st.bar_chart(daily["orders"].tail(30))
    with right:
        st.subheader("Revenue mix")
        mix = view.pivot_table(index="date", columns="region", values="revenue_k", aggfunc="sum")
        st.area_chart(mix.rolling(smooth, min_periods=1).mean())

with regions_tab:
    st.subheader("Region summary")
    summary = view.groupby("region").agg(revenue_k=("revenue_k", "sum"), orders=("orders", "sum")).reset_index()
    cols = st.columns(max(len(summary), 1))
    for col, row in zip(cols, summary.itertuples()):
        with col.container(border=True):
            st.markdown(f"**{row.region}**")
            st.metric("Revenue", f"${row.revenue_k / 1000:,.2f}M")
            st.progress(min(row.revenue_k / summary["revenue_k"].max(), 1.0))
    st.warning("LATAM is below plan for the third week in a row.")

with data_tab:
    st.subheader("Raw data")
    st.dataframe(view.sort_values("date", ascending=False).head(200), hide_index=True)
    st.download_button("Download CSV", view.to_csv(index=False), "revenue.csv", "text/csv")
    with st.expander("How this is calculated"):
        st.code(
            "select date, region, sum(amount) / 1000 as revenue_k, count(*) as orders\n"
            "from finance.orders\n"
            "where status = 'complete'\n"
            "group by 1, 2",
            language="sql",
        )

# ---------- actions ----------
st.header("Share this report")
with st.form("share"):
    a, b = st.columns(2)
    email = a.text_input("Email", placeholder="you@acme.com")
    cadence = b.selectbox("Send", ["Weekly", "Daily", "Monthly"])
    note = st.text_area("Note", placeholder="Anything the team should know?")
    sent = st.form_submit_button("Subscribe", type="primary")
if sent:
    st.success(f"Subscribed {email or 'you'} to the {cadence.lower()} report.")
    st.balloons()

b1, b2, b3 = st.columns(3)
if b1.button("Refresh data"):
    with st.spinner("Refreshing..."):
        load_data.clear()
    st.toast("Data refreshed")
b2.link_button("Open in Snowsight", "https://app.snowflake.com")
b3.feedback("thumbs")

# ---------- assistant ----------
st.header("Ask the data")
best = summary.sort_values("revenue_k", ascending=False).iloc[0]["region"] if len(summary) else "none"
with st.chat_message("user"):
    st.write("Which region had the most revenue?")
with st.chat_message("assistant"):
    st.write(f"{best} had the most revenue in this window.")

st.caption("Acme Corp · Finance Analytics · Internal use only")
