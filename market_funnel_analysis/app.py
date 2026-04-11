import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from analysis import *

st.set_page_config(page_title="Marketing Funnel Dashboard", layout="wide")

st.title("📊 Marketing Funnel Analysis Dashboard")

# ------------------------
# Load Data
# ------------------------
df = load_data("/home/bree/Downloads/olist_closed_deals_dataset.csv")
df = add_features(df)

# ------------------------
# FILTERS (Sidebar)
# ------------------------
st.sidebar.header("Filters")

# Channel filter
channels = df['Channel'].unique()
selected_channels = st.sidebar.multiselect(
    "Select Channel",
    channels,
    default=channels
)

# Date filter
df['Date'] = pd.to_datetime(df['Date'])
min_date, max_date = df['Date'].min(), df['Date'].max()

selected_date = st.sidebar.date_input(
    "Select Date Range",
    [min_date, max_date]
)

# Apply filters
filtered_df = df[
    (df['Channel'].isin(selected_channels)) &
    (df['Date'] >= pd.to_datetime(selected_date[0])) &
    (df['Date'] <= pd.to_datetime(selected_date[1]))
]

# ------------------------
# KPIs
# ------------------------
visitors, leads, customers, conversion = kpis(filtered_df)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Visitors", f"{visitors:,}")
col2.metric("Leads", f"{leads:,}")
col3.metric("Customers", f"{customers:,}")
col4.metric("Conversion Rate", f"{conversion:.2f}%")

st.markdown("---")

# ------------------------
# FUNNEL VISUALIZATION 🔥
# ------------------------
st.subheader("Funnel Overview")

fig = go.Figure(go.Funnel(
    y=["Visitors", "Leads", "Customers"],
    x=[visitors, leads, customers]
))

st.plotly_chart(fig, use_container_width=True)

# ------------------------
# CHANNEL PERFORMANCE
# ------------------------
st.subheader("Conversion by Channel")

channel_df = channel_performance(filtered_df)

fig2 = px.bar(
    channel_df,
    x="Channel",
    y="Visitor_to_Lead",
    color="Channel",
    title="Visitor to Lead Conversion"
)

st.plotly_chart(fig2, use_container_width=True)

# ------------------------
# DYNAMIC INSIGHTS 🔥
# ------------------------
st.markdown("## 🔍 Key Insights")

if not filtered_df.empty:

    # Best channel
    best_channel = channel_df.sort_values(
        by="Visitor_to_Lead", ascending=False
    ).iloc[0]

    # Worst drop-off
    avg_drop_vl = filtered_df['Drop_V_to_L'].mean()
    avg_drop_lc = filtered_df['Drop_L_to_C'].mean()

    biggest_drop = "Visitors → Leads" if avg_drop_vl > avg_drop_lc else "Leads → Customers"

    st.write(f"""
- **{best_channel['Channel']}** generates the highest quality leads.

- The biggest drop-off occurs at the **{biggest_drop} stage**, indicating a key optimization opportunity.

👉 This suggests that improving this stage could significantly increase overall conversions.
""")

else:
    st.warning("Not enough data for insights")

# ------------------------
# RECOMMENDATIONS
# ------------------------
st.markdown("## 💡 Recommendations")

st.write("""
- Improve landing pages to increase visitor-to-lead conversion
- Optimize lead nurturing and follow-up processes
- Invest more in high-performing channels
- Reduce friction in signup or checkout process
""")

# ------------------------
# RAW DATA
# ------------------------
with st.expander("View Data"):
    st.dataframe(filtered_df)