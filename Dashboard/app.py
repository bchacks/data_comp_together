import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Set page config
st.set_page_config(page_title="RTX Compensation Personal Benchmark", layout="wide")

st.title("📊 RTX Compensation Personal Benchmark")
st.markdown("""
Benchmarking your compensation against peers with similar roles, education, and experience.
""")

# Load Data
@st.cache_data
def load_data():
    paths = [
        "Cleaned Data/standardized_compensation_data.csv",
        "../Cleaned Data/standardized_compensation_data.csv",
        os.path.join(os.path.dirname(__file__), "..", "Cleaned Data", "standardized_compensation_data.csv")
    ]
    for file_path in paths:
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)
            df['Salary'] = pd.to_numeric(df['Salary'], errors='coerce')
            df['Merit_Percentage'] = pd.to_numeric(df['Merit_Percentage'], errors='coerce')
            df['Bonus'] = pd.to_numeric(df['Bonus'], errors='coerce')
            df['Experience_Years'] = pd.to_numeric(df['Experience_Years'], errors='coerce')
            # Filter out extreme outliers for better visualization
            df = df[df['Salary'] > 20000] 
            return df
    return None

df = load_data()

if df is not None:
    # --- SIDEBAR FILTERS ---
    st.sidebar.header("Your Profile")
    
    # BU Filter
    bus = sorted(df['Business_Unit'].unique().tolist())
    selected_bus = st.sidebar.multiselect("Business Units", bus, default=bus)
    
    # Grade Filter
    grades = sorted(df['Pay_Grade'].unique().astype(str).tolist())
    selected_grades = st.sidebar.multiselect("Pay Grades", grades, default=[g for g in grades if g.startswith(('P', 'M'))])

    # Education Filter
    edu_options = sorted(df['Degrees'].dropna().unique().tolist())
    selected_edu = st.sidebar.multiselect("Education Level", edu_options, default=edu_options)

    # Experience Slider
    valid_exp = df['Experience_Years'].dropna()
    max_exp = int(valid_exp.max()) if not valid_exp.empty else 50
    exp_range = st.sidebar.slider("Years of Experience (Applies only to 2024-2026)", 0, max_exp, (0, max_exp))

    # Survey Year Filter
    years = sorted(df['Survey_Year'].unique().tolist())
    default_years = [y for y in years if y in [2025, 2026]]
    selected_years = st.sidebar.multiselect("Survey Years", years, default=default_years)

    # --- FILTERING LOGIC ---
    # We must allow nulls for Experience and Education to support 2023/2024 data that might lack them
    mask = (
        (df['Survey_Year'].isin(selected_years)) & 
        (df['Business_Unit'].isin(selected_bus)) & 
        (df['Pay_Grade'].isin(selected_grades)) &
        ((df['Degrees'].isin(selected_edu)) | (df['Degrees'].isna())) &
        ((df['Experience_Years'].between(exp_range[0], exp_range[1])) | (df['Experience_Years'].isna()))
    )
    
    filtered_df = df[mask]

    # --- KEY METRICS ---
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Responses", len(filtered_df))
    col2.metric("Median Salary", f"${filtered_df['Salary'].median():,.0f}" if len(filtered_df) > 0 else "$0")
    col3.metric("Median Merit", f"{filtered_df['Merit_Percentage'].median():.1f}%" if len(filtered_df) > 0 else "0%")
    col4.metric("Median Bonus", f"${filtered_df['Bonus'].median():,.0f}" if len(filtered_df) > 0 else "$0")

    # --- ROW 1: SALARY DISTRIBUTIONS ---
    st.divider()
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Salary Spread & Quartiles")
        if not filtered_df.empty:
            # Convert Survey_Year to string for plotting to ensure discrete colors
            plot_df = filtered_df.copy()
            plot_df['Survey_Year'] = plot_df['Survey_Year'].astype(str)
            fig_sal_violin = px.violin(
                plot_df, 
                y="Salary", 
                x="Survey_Year", 
                color="Survey_Year",
                box=True, 
                points=None,
                title="Salary Range by Year"
            )
            st.plotly_chart(fig_sal_violin, use_container_width=True)
        else:
            st.warning("No data for current filters.")

    with c2:
        st.subheader("Salary Distribution")
        if not filtered_df.empty:
            # Convert Survey_Year to string for plotting to ensure discrete colors
            plot_df = filtered_df.copy()
            plot_df['Survey_Year'] = plot_df['Survey_Year'].astype(str)
            fig_sal_curve = px.histogram(
                plot_df, 
                x="Salary", 
                color="Survey_Year",
                nbins=50,
                barmode='overlay',
                title="Salary Distribution"
            )
            fig_sal_curve.update_traces(opacity=0.6)
            fig_sal_curve.update_layout(yaxis_title="Number of People")
            st.plotly_chart(fig_sal_curve, use_container_width=True)

    # --- ROW 2: MERIT & BONUS DISTRIBUTIONS ---
    st.divider()
    c3, c4 = st.columns(2)

    with c3:
        st.subheader("Merit Increase Distribution")
        if not filtered_df.empty:
            # Convert Survey_Year to string for plotting to ensure discrete colors
            plot_df = filtered_df.copy()
            plot_df['Survey_Year'] = plot_df['Survey_Year'].astype(str)
            fig_merit_curve = px.histogram(
                plot_df, 
                x="Merit_Percentage", 
                color="Survey_Year",
                nbins=30,
                barmode='overlay',
                title="Merit Increase Distribution"
            )
            fig_merit_curve.update_traces(opacity=0.6)
            fig_merit_curve.update_layout(yaxis_title="Number of People")
            st.plotly_chart(fig_merit_curve, use_container_width=True)

    with c4:
        st.subheader("Bonus Distribution")
        if not filtered_df.empty:
            # Filter out 0 for Bonus curve to see actual payout distributions better
            bonus_df = filtered_df[filtered_df['Bonus'] > 0].copy()
            if not bonus_df.empty:
                # Convert Survey_Year to string for plotting to ensure discrete colors
                bonus_df['Survey_Year'] = bonus_df['Survey_Year'].astype(str)
                fig_bonus_curve = px.histogram(
                    bonus_df, 
                    x="Bonus", 
                    color="Survey_Year",
                    nbins=30,
                    barmode='overlay',
                    title="Bonus Distribution (>$0)"
                )
                fig_bonus_curve.update_traces(opacity=0.6)
                fig_bonus_curve.update_layout(yaxis_title="Number of People")
                st.plotly_chart(fig_bonus_curve, use_container_width=True)
            else:
                st.info("No bonus data available for current selection.")

    # --- ROW 3: BAR CHART COMPARISON ---
    st.divider()
    st.subheader("Median Salary by Pay Grade")
    if not filtered_df.empty:
        bar_df = filtered_df.groupby(['Pay_Grade', 'Survey_Year'])['Salary'].median().reset_index()
        # Convert to string to ensure discrete colors
        bar_df['Survey_Year'] = bar_df['Survey_Year'].astype(str)
        fig_bar = px.bar(
            bar_df,
            x="Pay_Grade",
            y="Salary",
            color="Survey_Year",
            barmode="group",
            title="Median Salary Comparison",
            labels={"Salary": "Median Salary ($)"},
            category_orders={"Survey_Year": [str(y) for y in years]}
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # --- ROW 4: EXPERIENCE VS SALARY ---
    st.divider()
    st.subheader("Salary vs. Experience")
    if not filtered_df.empty:
        # Convert Survey_Year to string for plotting to ensure discrete colors
        plot_df = filtered_df.copy()
        plot_df['Survey_Year'] = plot_df['Survey_Year'].astype(str)
        fig_scatter = px.scatter(
            plot_df,
            x="Experience_Years",
            y="Salary",
            color="Pay_Grade",
            hover_data=['Survey_Year', 'Business_Unit', 'Degrees'],
            title="Salary vs. Experience by Pay Grade",
            labels={"Experience_Years": "Experience (Years)"}
        )
        # Add more granular tick marks for X, but less for Y to avoid crowding
        fig_scatter.update_xaxes(dtick=2, gridcolor='LightGrey')
        fig_scatter.update_yaxes(dtick=50000, gridcolor='LightGrey')
        st.plotly_chart(fig_scatter, use_container_width=True)

    # --- DATA TABLE ---
    with st.expander("View Detailed Response Data"):
        st.dataframe(filtered_df.sort_values("Timestamp", ascending=False))

else:
    st.error("Could not find standardized_compensation_data.csv.")
