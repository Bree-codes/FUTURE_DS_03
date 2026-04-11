import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Marketing Funnel Dashboard", layout="wide")

st.title("📊 Marketing Funnel Analysis Dashboard")

# ------------------------
# LOAD DATA
# ------------------------
@st.cache_data
def load_data():
    leads = pd.read_csv("data/olist_marketing_qualified_leads_dataset.csv")
    deals = pd.read_csv("data/olist_closed_deals_dataset.csv")

    # Merge datasets
    df = leads.merge(deals, on="mql_id", how="left")

    # Convert date
    df['first_contact_date'] = pd.to_datetime(df['first_contact_date'])

    # Create conversion column
    df['Converted'] = df['won_date'].notna().astype(int)

    return df

df = load_data()

# ------------------------
# FILTERS
# ------------------------
st.sidebar.header("Filters")

# Channel filter
channels = df['origin'].dropna().unique()
selected_channels = st.sidebar.multiselect(
    "Select Channel",
    options=channels,
    default=channels
)

# Date filter
min_date = df['first_contact_date'].min()
max_date = df['first_contact_date'].max()

date_range = st.sidebar.date_input(
    "Select Date Range",
    [min_date, max_date]
)

# Apply filters
filtered_df = df[
    (df['origin'].isin(selected_channels)) &
    (df['first_contact_date'] >= pd.to_datetime(date_range[0])) &
    (df['first_contact_date'] <= pd.to_datetime(date_range[1]))
]

# ------------------------
# KPIs
# ------------------------
total_leads = len(filtered_df)
customers = filtered_df['Converted'].sum()
conversion_rate = (customers / total_leads) * 100 if total_leads > 0 else 0

col1, col2, col3 = st.columns(3)

col1.metric("Total Leads", f"{total_leads:,}")
col2.metric("Converted Customers", f"{customers:,}")
col3.metric("Conversion Rate", f"{conversion_rate:.2f}%")

st.markdown("---")

# ------------------------
# FUNNEL VISUALIZATION 🔥
# ------------------------
st.subheader("Funnel Overview")

fig = go.Figure(go.Funnel(
    y=["Leads", "Customers"],
    x=[total_leads, customers]
))

st.plotly_chart(fig, use_container_width=True)

# ------------------------
# CHANNEL PERFORMANCE
# ------------------------
st.subheader("Conversion Rate by Channel")

channel_df = (
    filtered_df.groupby('origin')['Converted']
    .mean()
    .reset_index()
    .sort_values(by="Converted", ascending=False)
)

fig2 = px.bar(
    channel_df,
    x="origin",
    y="Converted",
    color="origin",
    labels={"origin": "Channel", "Converted": "Conversion Rate"},
)

st.plotly_chart(fig2, use_container_width=True)

# ------------------------
# CONVERSION TREND (BONUS 🔥)
# ------------------------
st.subheader("Conversion Trend Over Time")

trend_df = (
    filtered_df.groupby(filtered_df['first_contact_date'].dt.to_period("M"))['Converted']
    .mean()
    .reset_index()
)

trend_df['first_contact_date'] = trend_df['first_contact_date'].astype(str)

fig3 = px.line(
    trend_df,
    x="first_contact_date",
    y="Converted",
    markers=True,
    labels={"first_contact_date": "Month", "Converted": "Conversion Rate"}
)

st.plotly_chart(fig3, use_container_width=True)

# ------------------------
# DYNAMIC INSIGHTS 🔥
# ------------------------
st.markdown("## 🔍 Key Insights")

if not filtered_df.empty:

    best_channel = channel_df.iloc[0]
    worst_channel = channel_df.iloc[-1]

    st.write(f"""
- **{best_channel['origin']}** is the highest-performing channel, generating the most converting leads.

- **{worst_channel['origin']}** has the lowest conversion rate, suggesting low-quality traffic or poor targeting.

- Overall conversion rate is **{conversion_rate:.2f}%**, meaning a significant portion of leads do not convert.

👉 This indicates an opportunity to improve **lead nurturing and sales follow-up processes**.
""")

else:
    st.warning("Not enough data for insights.")

# ------------------------
# RECOMMENDATIONS
# ------------------------
st.markdown("## 💡 Recommendations")

st.write("""
- Invest more in high-performing channels to maximize ROI  
- Re-evaluate targeting strategy for low-performing channels  
- Improve lead nurturing (emails, follow-ups, engagement)  
- Optimize sales conversion process to reduce drop-offs  
""")

# ------------------------
# RAW DATA
# ------------------------
with st.expander("View Raw Data"):
    st.dataframe(filtered_df)