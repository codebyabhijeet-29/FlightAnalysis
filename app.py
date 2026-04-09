import streamlit as st
import pandas as pd
from data_loader import load_data
from utils import (
    plot_delay_distribution, 
    plot_avg_delay_by_airline, 
    plot_delays_over_time,
    plot_route_heatmap
)

# Page Configuration with Premium Vibe
st.set_page_config(
    page_title="Flight Delay Explorer",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for UI polish
st.markdown("""
<style>
    /* Metric Cards */
    div[data-testid="metric-container"] {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 5% 5% 5% 10%;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: transform 0.2s ease-in-out;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.2);
    }
    
    /* Header Gradient */
    h1 {
        background: -webkit-linear-gradient(45deg, #FF4B4B, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        margin-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)

# Application Header
st.title("✈️ Flight Delay & Route Analyzer")
st.markdown("An interactive dashboard to explore flight performance, delays, and routes.")

# Load Data
with st.spinner("Loading and processing flight data..."):
    df = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filter Options")

# Airline Filter
all_airlines = ["All"] + list(df['Airline'].unique())
selected_airline = st.sidebar.selectbox("Select Airline", all_airlines)

# Route Filter
all_origins = ["All"] + list(df['Origin'].unique())
selected_origin = st.sidebar.selectbox("Select Origin Airport", all_origins)

# Date Filter
min_date = df['Date'].min().date()
max_date = df['Date'].max().date()
date_range = st.sidebar.date_input("Date Range", [min_date, max_date])

# Apply Filters
filtered_df = df.copy()
if selected_airline != "All":
    filtered_df = filtered_df[filtered_df['Airline'] == selected_airline]
if selected_origin != "All":
    filtered_df = filtered_df[filtered_df['Origin'] == selected_origin]
if len(date_range) == 2:
    start_d, end_d = date_range
    filtered_df = filtered_df[(filtered_df['Date'].dt.date >= start_d) & (filtered_df['Date'].dt.date <= end_d)]

# Handle empty data post-filtering
if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# --- KPIs ---
st.markdown("### Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

total_flights = len(filtered_df)
avg_delay = filtered_df['DepDelay'].mean()
cancel_rate = (filtered_df['Cancelled'].sum() / total_flights) * 100
delayed_rate = (filtered_df['IsDelayed'].sum() / total_flights) * 100

with col1:
    st.metric("Total Flights", f"{total_flights:,}")
with col2:
    st.metric("Average Delay", f"{avg_delay:.1f} mins", delta_color="inverse")
with col3:
    st.metric("Delayed Flights (>15m)", f"{delayed_rate:.1f}%", delta_color="inverse")
with col4:
    st.metric("Cancellation Rate", f"{cancel_rate:.2f}%", delta_color="inverse")

st.divider()

# --- VISUALIZATIONS ---

# Row 1: Time Series & Airline Comparison
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    fig_time = plot_delays_over_time(filtered_df)
    st.plotly_chart(fig_time, width='stretch')

with row1_col2:
    fig_airline = plot_avg_delay_by_airline(filtered_df)
    st.plotly_chart(fig_airline, use_container_width=True)

# Row 2: Distribution & Route Map
row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    fig_dist = plot_delay_distribution(filtered_df)
    st.plotly_chart(fig_dist, use_container_width=True)

with row2_col2:
    fig_heatmap = plot_route_heatmap(filtered_df)
    st.plotly_chart(fig_heatmap, use_container_width=True)

# --- RAW DATA EXPANDER ---
with st.expander("View Raw Data"):
    st.dataframe(filtered_df.head(100), use_container_width=True)
