import pandas as pd
import numpy as np
import os
import streamlit as st
import datetime

@st.cache_data
def load_data():
    """
    Loads flight data for analysis. First tries to load a public dataset if configured,
    otherwise generates a highly realistic synthetic dataset matching DOT schema.
    """
    csv_path = "flights_data.csv"
    
    if os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path)
            return preprocess_data(df)
        except Exception as e:
            st.warning(f"Failed to load local CSV: {e}. Generating synthetic data instead.")
    
    # Generate realistic synthetic data if CSV isn't available
    return generate_synthetic_data()

def generate_synthetic_data(num_records=50000):
    """
    Generates a realistic synthetic flight dataset.
    """
    np.random.seed(42)
    
    dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq='min')
    sampled_dates = np.random.choice(dates, size=num_records, replace=False)
    
    airlines = ['Delta', 'United', 'American', 'Southwest', 'JetBlue', 'Spirit', 'Alaska']
    origins = ['JFK', 'LAX', 'ORD', 'DFW', 'DEN', 'ATL', 'SFO', 'SEA', 'MIA', 'BOS']
    destinations = ['JFK', 'LAX', 'ORD', 'DFW', 'DEN', 'ATL', 'SFO', 'SEA', 'MIA', 'BOS']
    
    df = pd.DataFrame({
        'Date': sampled_dates,
        'Airline': np.random.choice(airlines, size=num_records, p=[0.2, 0.2, 0.15, 0.15, 0.1, 0.1, 0.1]),
        'Origin': np.random.choice(origins, size=num_records),
        'Destination': np.random.choice(destinations, size=num_records),
    })
    
    # Ensure origin != destination
    same_mask = df['Origin'] == df['Destination']
    df.loc[same_mask, 'Destination'] = np.roll(df.loc[same_mask, 'Destination'], 1)
    
    # Simulate delays
    # Base delay distribution (mostly on time, some long delays)
    is_delayed = np.random.binomial(1, 0.25, size=num_records) # 25% chance of delay
    
    # Departure delays: log-normal distribution for those delayed, otherwise roughly 0 to 10
    dep_delays = np.where(
        is_delayed,
        np.random.lognormal(mean=3.0, sigma=0.8, size=num_records),
        np.random.normal(loc=0, scale=5, size=num_records)
    )
    df['DepDelay'] = dep_delays
    
    # Arrival delays correlate highly with departure delays
    arr_delays = dep_delays + np.random.normal(loc=-5, scale=10, size=num_records)
    df['ArrDelay'] = arr_delays
    
    # Cancellations
    # 2% cancellation rate, slightly higher if delayed
    prob_cancel = np.where(dep_delays > 60, 0.1, 0.01)
    random_cancel = np.random.uniform(0, 1, size=num_records)
    df['Cancelled'] = (random_cancel < prob_cancel).astype(int)
    
    # Distance
    df['Distance'] = np.random.normal(loc=1000, scale=400, size=num_records)
    df['Distance'] = df['Distance'].clip(lower=100, upper=3000)
    
    return preprocess_data(df)

def preprocess_data(df):
    """
    Cleans and preprocesses the dataset.
    """
    # Create temporal features
    df['Date'] = pd.to_datetime(df['Date'])
    df['Month'] = df['Date'].dt.month
    df['DayOfWeek'] = df['Date'].dt.day_name()
    df['Hour'] = df['Date'].dt.hour
    
    # Define route
    df['Route'] = df['Origin'] + " - " + df['Destination']
    
    # Binary delay indicator (>15 min is standard DOT metric)
    df['IsDelayed'] = (df['DepDelay'] > 15).astype(int)
    
    # Cap outrageous delays for visualization purposes
    df['DepDelay'] = df['DepDelay'].clip(lower=-30, upper=300)
    df['ArrDelay'] = df['ArrDelay'].clip(lower=-60, upper=300)
    
    return df
