
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Tea Kadai Analytics", page_icon="☕", layout="wide")

# Item: (price, cost, daily average qty, rain effect)
MENU = {
    "Tea": (12, 5, 180, 1.25),
    "Coffee": (15, 7, 70, 1.15),
    "Bajji": (10, 4, 90, 1.60),
    "Vadai": (8, 3, 110, 1.35),
    "Rose Milk": (25, 12, 40, 0.55),
}


# ---------- 1. Data (practice-ku fake data) ----------
@st.cache_data
def make_data():
    rng = np.random.default_rng(42)
    rows = []
    for date in pd.date_range("2026-09-01", "2026-11-30"):
        rainy = rng.random() < 0.3
        weekend = date.dayofweek >= 5
        for item, (price, cost, base, rain_effect) in MENU.items():
            qty = base * (rain_effect if rainy else 1) * (1.2 if weekend else 1)
            qty = int(rng.poisson(qty))
            rows.append({
                "Date": date,
                "Weather": "Rainy" if rainy else "Dry",
                "Item": item,
                "Qty": qty,
                "Sales": qty * price,
                "Profit": qty * (price - cost),
            })
    return pd.DataFrame(rows)


df = make_data()

# ---------- 2. Filters ----------
st.sidebar.header("Filters")
items = st.sidebar.multiselect("Items", list(MENU), default=list(MENU))
weather = st.sidebar.radio("Weather", ["All", "Rainy", "Dry"])
first, last = df["Date"].min().date(), df["Date"].max().date()
dates = st.sidebar.date_input("Dates", (first, last), min_value=first, max_value=last)

data = df[df["Item"].isin(items)]
if weather != "All":
    data = data[data["Weather"] == weather]
if len(dates) == 2:  # start, end rendum select panna mattum filter
    data = data[data["Date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]

st.title("☕ Tea Kadai Analytics")
st.caption("Mazha vandha bajji sales eruma? Data paathu kandupidinga.")

if data.empty:
    st.warning("Indha filter-ku data illa. Filter maathi paarunga.")
    st.stop()

# ---------- 3. KPI cards ----------
daily = data.groupby(["Date", "Weather"], as_index=False)[["Sales", "Profit"]].sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total sales", f"₹{data['Sales'].sum():,}")
c2.metric("Total profit", f"₹{data['Profit'].sum():,}")
c3.metric("Avg daily sales", f"₹{daily['Sales'].mean():,.0f}")
c4.metric("Best item (profit)", data.groupby("Item")["Profit"].sum().idxmax())

# ---------- 4. Charts ----------
st.subheader("Daily sales trend")
st.plotly_chart(px.line(daily, x="Date", y="Sales"))

left, right = st.columns(2)

with left:
    st.subheader("Item-wise profit")
    by_item = data.groupby("Item", as_index=False)["Profit"].sum().sort_values("Profit")
    st.plotly_chart(px.bar(by_item, x="Profit", y="Item", orientation="h"))

with right:
    st.subheader("Rainy vs Dry (avg qty per day)")
    rain = data.groupby(["Item", "Weather"], as_index=False)["Qty"].mean()
    st.plotly_chart(px.bar(rain, x="Item", y="Qty", color="Weather", barmode="group"))

# ---------- 5. Raw data + download ----------
with st.expander("Raw data paakanuma?"):
    st.dataframe(data, hide_index=True)
    st.download_button("Download CSV", data.to_csv(index=False), "tea_kadai.csv")