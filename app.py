
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Sales Performance Dashboard", layout="wide")

st.title("📊 Sales Performance Dashboard")
st.write("This dashboard uses the mock_sales_data.csv you uploaded.")

# --- Load data ---
@st.cache_data
def load_data(path: str):
    df = pd.read_csv(path, parse_dates=["Date"])  # ensure Date parsed
    return df

csv_path = "mock_sales_data.csv"
df = load_data(csv_path)

# --- Sidebar filters ---
st.sidebar.header("Filters")
regions = sorted(df["Region"].unique())
products = sorted(df["Product"].unique())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)
selected_products = st.sidebar.multiselect("Product", products, default=products)

# filter dataframe
fdf = df[df["Region"].isin(selected_regions) & df["Product"].isin(selected_products)]

# --- KPI cards ---
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Sales", f"{int(fdf['Sales Amount'].sum()):,}")
with col2:
    st.metric("Avg. Quantity", f"{fdf['Quantity'].mean():.2f}")
with col3:
    st.metric("Rows", f"{len(fdf):,}")

st.divider()

# --- Charts ---
# Bar: Sales by Region
bar_df = fdf.groupby("Region", as_index=False)["Sales Amount"].sum()
fig_bar = px.bar(bar_df, x="Region", y="Sales Amount", title="Sales Amount by Region", color="Region")
fig_bar.update_layout(legend_title_text="Region")

# Pie: Sales by Product
pie_df = fdf.groupby("Product", as_index=False)["Sales Amount"].sum()
fig_pie = px.pie(pie_df, names="Product", values="Sales Amount", title="Sales Distribution by Product")

# Line: Sales trend
line_df = fdf.sort_values("Date")
fig_line = px.line(line_df, x="Date", y="Sales Amount", title="Sales Trend Over Time", markers=True)

col_a, col_b = st.columns(2)
with col_a:
    st.plotly_chart(fig_bar, use_container_width=True)
with col_b:
    st.plotly_chart(fig_pie, use_container_width=True)

st.plotly_chart(fig_line, use_container_width=True)

# --- Data table ---
st.subheader("Data preview")
st.dataframe(fdf.head(20))

# --- Download filtered data ---
@st.cache_data
def to_csv_bytes(df):
    return df.to_csv(index=False).encode('utf-8')

st.download_button(
    label="⬇️ Download filtered data (CSV)",
    data=to_csv_bytes(fdf),
    file_name="filtered_sales.csv",
    mime="text/csv"
)
