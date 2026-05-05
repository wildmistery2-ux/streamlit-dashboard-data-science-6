import streamlit as st
import pandas as pd
import altair as alt

# 1. Page Configuration & Theme
st.set_page_config(page_title="Executive Retail Intelligence", layout="wide")

# Custom CSS for modern styling and neon metrics
st.markdown("""
    <style>
    [data-testid="stMetricValue"] { font-size: 32px; color: #00FFAA; }
    .stChart { border: 1px solid #333; border-radius: 12px; padding: 15px; background: #0E1117; }
    </style>
    """, unsafe_allow_html=True)

# 2. Data Loading Function
@st.cache_data
def load_data():
    # Referencing the file name verbatim as requested
    df = pd.read_csv("project1_df.csv")
    # Clean dates and handle errors to prevent chart breaks
    df['Purchase Date'] = pd.to_datetime(df['Purchase Date'], dayfirst=True, errors='coerce')
    df = df.dropna(subset=['Purchase Date'])
    return df

try:
    df = load_data()

    # --- SIDEBAR CONTROLS ---
    st.sidebar.title("🎮 Dashboard Controls")
    st.sidebar.markdown("Filter the global data view below:")
    
    all_locations = sorted(df["Location"].unique())
    selected_locations = st.sidebar.multiselect(
        "📍 Select Cities", 
        options=all_locations, 
        default=all_locations[:5]
    )

    # Filter base dataframe by sidebar selection
    filtered_df = df[df["Location"].isin(selected_locations)]

    # --- TOP ROW: KPI METRICS ---
    st.title("🚀 Executive Retail Intelligence")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Revenue", f"₹{filtered_df['Net Amount'].sum():,.0f}")
    m2.metric("Orders", f"{len(filtered_df):,}")
    m3.metric("Avg. Basket", f"₹{filtered_df['Net Amount'].mean():,.2f}")
    m4.metric("Active Cities", f"{filtered_df['Location'].nunique()}")

    st.write("---")

    # --- INTERACTION LOGIC (The "Fix") ---
    # empty='all' ensures charts aren't blank on load
    brush_selection = alt.selection_interval(encodings=['x'], empty='all')
    click_selection = alt.selection_point(fields=['Product Category'], empty='all')

    # --- MIDDLE ROW: INTERACTIVE ANALYTICS ---
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("📈 Revenue Timeline (Drag mouse to Filter)")
        # Area chart with gradient
        timeseries = alt.Chart(filtered_df).mark_area(
            line={'color':'#00FFAA'},
            color=alt.Gradient(
                gradient='linear',
                stops=[alt.GradientStop(color='#00FFAA', offset=0),
                       alt.GradientStop(color='transparent', offset=1)],
                x1=1, x2=1, y1=1, y2=0
            )
        ).encode(
            x=alt.X("Purchase Date:T", title="Date"),
            y=alt.Y("sum(Net Amount):Q", title="Revenue (₹)"),
            tooltip=[alt.Tooltip("Purchase Date:T", title="Date"), 
                     alt.Tooltip("sum(Net Amount):Q", title="Total Sales", format=",.2f")]
        ).add_params(brush_selection).properties(height=380)
        
        st.altair_chart(timeseries, use_container_width=True)

    with col_right:
        st.subheader("🎯 Sales by Category")
        # Bar Chart that reacts to the timeline brush
        category_bars = alt.Chart(filtered_df).mark_bar(cornerRadiusEnd=5).encode(
            y=alt.Y("Product Category:N", sort='-x', title=None),
            x=alt.X("sum(Net Amount):Q", title="Revenue (₹)"),
            color=alt.condition(click_selection, alt.value("#00FFAA"), alt.value("#333")),
            tooltip=["Product Category", alt.Tooltip("sum(Net Amount):Q", format=",.2f")]
        ).transform_filter(
            brush_selection  # Filters based on time selection
        ).add_params(
            click_selection  # Allows clicking a bar
        ).properties(height=380)
        
        st.altair_chart(category_bars, use_container_width=True)

    # --- BOTTOM ROW: HEATMAP ---
    st.subheader("💳 Payment Methods by City")
    
    heatmap = alt.Chart(filtered_df).mark_rect().encode(
        x=alt.X("Location:N", title="City"),
        y=alt.Y("Purchase Method:N", title="Payment Method"),
        color=alt.Color("count():Q", scale=alt.Scale(scheme='viridis'), title="Txns"),
        tooltip=["Location", "Purchase Method", "count()"]
    ).transform_filter(
        brush_selection # Heatmap updates as you drag the timeline
    ).properties(height=300)

    st.altair_chart(heatmap, use_container_width=True)

    # --- DATA EXPLORER ---
    with st.expander("🔍 View Raw Transaction Details"):
        st.dataframe(filtered_df.sort_values("Purchase Date", ascending=False), use_container_width=True)

except FileNotFoundError:
    st.error("Error: 'project1_df.csv' not found. Please ensure the file is in the same directory as this app.")
except Exception as e:
    st.error(f"An unexpected error occurred: {e}")