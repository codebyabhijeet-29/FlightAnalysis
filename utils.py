import plotly.express as px
import plotly.graph_objects as go

# Advanced aesthetic settings
THEME_COLOR = "#FF4B4B" # Streamlit's primary red/pink
BG_COLOR = "rgba(0,0,0,0)" # Transparent background for seamless look
FONT_FAMILY = "Inter, sans-serif"

def apply_custom_theme(fig):
    """
    Applies custom aesthetics to Plotly figures to make them look premium.
    """
    fig.update_layout(
        plot_bgcolor=BG_COLOR,
        paper_bgcolor=BG_COLOR,
        font=dict(family=FONT_FAMILY, color="#E0E0E0"),
        title=dict(font=dict(size=20, weight='bold'), pad=dict(b=20)),
        margin=dict(l=40, r=40, t=60, b=40),
        hoverlabel=dict(
            bgcolor="#2b2b36",
            font_size=14,
            font_family=FONT_FAMILY
        ),
        xaxis=dict(showgrid=False, zeroline=False, color="#9ca3af"),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.1)", zeroline=False, color="#9ca3af"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    return fig

def plot_delay_distribution(df):
    """
    Plots the distribution of departure delays.
    """
    fig = px.histogram(
        df, 
        x='DepDelay',
        nbins=60,
        color_discrete_sequence=['#3b82f6'],
        title='Distribution of Departure Delays',
        labels={'DepDelay': 'Departure Delay (Minutes)', 'count': 'Number of Flights'},
        opacity=0.8
    )
    # Add vertical line for "Delayed" threshold (15 mins)
    fig.add_vline(x=15, line_width=2, line_dash="dash", line_color=THEME_COLOR, annotation_text="15m Threshold")
    
    return apply_custom_theme(fig)

def plot_avg_delay_by_airline(df):
    """
    Bar chart showing average delay per airline.
    """
    summary = df.groupby('Airline', as_index=False)['DepDelay'].mean().sort_values(by='DepDelay', ascending=False)
    
    fig = px.bar(
        summary, 
        x='Airline', 
        y='DepDelay',
        color='DepDelay',
        color_continuous_scale=[(0, '#10b981'), (0.5, '#f59e0b'), (1, '#ef4444')],
        title='Average Departure Delay by Airline',
        labels={'DepDelay': 'Avg Delay (Minutes)'}
    )
    
    fig.update_layout(coloraxis_showscale=False)
    return apply_custom_theme(fig)

def plot_delays_over_time(df):
    """
    Line chart showing average delay trend over months.
    """
    summary = df.groupby('Month', as_index=False)['DepDelay'].mean()
    month_map = {1:'Jan', 2:'Feb', 3:'Mar', 4:'Apr', 5:'May', 6:'Jun', 
                 7:'Jul', 8:'Aug', 9:'Sep', 10:'Oct', 11:'Nov', 12:'Dec'}
    summary['Month_Name'] = summary['Month'].map(month_map)
    summary = summary.sort_values('Month')
    
    fig = px.line(
        summary, 
        x='Month_Name', 
        y='DepDelay',
        markers=True,
        title='Average Delay Trend (Monthly)',
        color_discrete_sequence=['#8b5cf6']
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=8, color=THEME_COLOR))
    return apply_custom_theme(fig)

def plot_route_heatmap(df):
    """
    Heatmap of Origin vs Destination by average delay.
    """
    # Only take top 10 origins/destinations to avoid overcrowding
    top_origins = df['Origin'].value_counts().nlargest(10).index
    df_filtered = df[df['Origin'].isin(top_origins) & df['Destination'].isin(top_origins)]
    
    pivot = df_filtered.pivot_table(index='Origin', columns='Destination', values='DepDelay', aggfunc='mean')
    
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale='Viridis',
        hoverongaps=False
    ))
    
    fig.update_layout(title='Heatmap: Origin-Destination Avg Delay')
    return apply_custom_theme(fig)
