import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression

# Load processed data
@st.cache_data
def load_data():
    store_agg = pd.read_csv('store_agg.csv')
    monthly_sales = pd.read_csv('monthly_sales.csv')
    importance = pd.read_csv('importance.csv')
    return store_agg, monthly_sales, importance

store_agg, monthly_sales, importance = load_data()

# Load regression model (retrain for what-if)
X_reg = store_agg[['Temperature', 'Fuel_Price', 'CPI', 'Unemployment']]
y_reg = store_agg['Weekly_Sales']
reg = LinearRegression()
reg.fit(X_reg, y_reg)

def what_if_analysis(temp_change=0, fuel_change=0, cpi_change=0, unemp_change=0):
    new_temp = store_agg['Temperature'] + temp_change
    new_fuel = store_agg['Fuel_Price'] + fuel_change
    new_cpi = store_agg['CPI'] + cpi_change
    new_unemp = store_agg['Unemployment'] + unemp_change
    predicted_sales = reg.predict(pd.DataFrame({
        'Temperature': new_temp,
        'Fuel_Price': new_fuel,
        'CPI': new_cpi,
        'Unemployment': new_unemp
    }))
    return predicted_sales.mean()

# Dashboard Title
st.title("AI-Driven Multi-Branch Business Performance Benchmarking and Decision Support System")

# KPIs
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Stores", len(store_agg))
with col2:
    st.metric("Average Sales", f"${store_agg['Weekly_Sales'].mean():,.2f}")
with col3:
    st.metric("Top Performance Score", f"{store_agg['Performance_Score'].max():.2f}")

# Store Filter
st.sidebar.header("Filters")
selected_store = st.sidebar.selectbox("Select Store for Details", store_agg['Store'].unique())
store_data = store_agg[store_agg['Store'] == selected_store]

st.sidebar.subheader(f"Store {selected_store} Details")
st.sidebar.write(f"Category: {store_data['Category'].values[0]}")
st.sidebar.write(f"Performance Score: {store_data['Performance_Score'].values[0]:.2f}")
st.sidebar.write(f"Recommendation: {store_data['Recommendation'].values[0]}")

# Visualizations
st.header("Exploratory Data Analysis")

col1, col2 = st.columns(2)
with col1:
    st.subheader("Sales Distribution Across Branches")
    fig, ax = plt.subplots()
    sns.histplot(store_agg['Weekly_Sales'], kde=True, bins=20, ax=ax)
    ax.set_xlabel('Average Weekly Sales')
    ax.set_ylabel('Number of Branches')
    st.pyplot(fig)

with col2:
    st.subheader("Monthly Sales Trends")
    fig, ax = plt.subplots()
    sns.lineplot(data=monthly_sales, x='Month', y='Weekly_Sales', marker='o', ax=ax)
    ax.set_xticks(range(1, 13))
    st.pyplot(fig)

st.subheader("Correlation Heatmap")
fig, ax = plt.subplots(figsize=(8, 6))
correlation_matrix = store_agg.drop('Store', axis=1).select_dtypes(include=[np.number]).corr()
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt='.2f', ax=ax)
st.pyplot(fig)

st.subheader("Outlier Detection")
fig, ax = plt.subplots()
sns.boxplot(data=store_agg, y='Weekly_Sales', ax=ax)
ax.set_ylabel('Average Weekly Sales')
st.pyplot(fig)

# Machine Learning Insights
st.header("Machine Learning Insights")

col1, col2 = st.columns(2)
with col1:
    st.subheader("Cluster Visualization")
    fig = px.scatter(store_agg, x='Weekly_Sales', y='CPI', color='Cluster',
                     title='Branch Clustering based on Sales and CPI')
    st.plotly_chart(fig)

with col2:
    st.subheader("Feature Importance")
    fig = px.bar(importance, x='Importance', y='Feature', orientation='h',
                 title='Regression Feature Importance')
    st.plotly_chart(fig)

# Business Intelligence
st.header("Business Intelligence")

st.subheader("Top Performing Stores")
top_10 = store_agg.head(10)[['Store', 'Performance_Score', 'Category', 'Recommendation']]
st.table(top_10)

st.subheader("Branch Categories Distribution")
category_counts = store_agg['Category'].value_counts()
fig = px.pie(values=category_counts.values, names=category_counts.index,
             title='Distribution of Branch Categories')
st.plotly_chart(fig)

# Advanced Features
st.header("Advanced Features")

# What-if Analysis
st.subheader("What-if Analysis")
st.write("Simulate the impact of economic factor changes on average sales.")

col1, col2, col3, col4 = st.columns(4)
with col1:
    temp_change = st.slider("Temperature Change (°F)", -10, 10, 0)
with col2:
    fuel_change = st.slider("Fuel Price Change ($)", -1.0, 1.0, 0.0, 0.1)
with col3:
    cpi_change = st.slider("CPI Change", -10, 10, 0)
with col4:
    unemp_change = st.slider("Unemployment Change (%)", -2.0, 2.0, 0.0, 0.1)

original_sales = store_agg['Weekly_Sales'].mean()
predicted_sales = what_if_analysis(temp_change, fuel_change, cpi_change, unemp_change)
impact = predicted_sales - original_sales

st.metric("Original Average Sales", f"${original_sales:,.2f}")
st.metric("Predicted Average Sales", f"${predicted_sales:,.2f}")
st.metric("Impact", f"${impact:,.2f}", delta=f"{impact/original_sales*100:.2f}%")

# Comparison
st.subheader("Top vs Low Performers Comparison")
top_avg = store_agg[store_agg['Category'] == 'High']['Weekly_Sales'].mean()
low_avg = store_agg[store_agg['Category'] == 'Low']['Weekly_Sales'].mean()
diff = top_avg - low_avg

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Top Performers Avg Sales", f"${top_avg:,.2f}")
with col2:
    st.metric("Low Performers Avg Sales", f"${low_avg:,.2f}")
with col3:
    st.metric("Difference", f"${diff:,.2f}")

# Radar Chart
st.subheader("Radar Chart for Selected Store")
fig = go.Figure()
fig.add_trace(go.Scatterpolar(
    r=[store_data['Weekly_Sales'].values[0]/1000000,
       store_data['Temperature'].values[0],
       store_data['Fuel_Price'].values[0],
       store_data['CPI'].values[0],
       store_data['Unemployment'].values[0]],
    theta=['Sales (M)', 'Temp', 'Fuel', 'CPI', 'Unemp'],
    fill='toself',
    name=f'Store {selected_store}'
))
fig.update_layout(
    polar=dict(radialaxis=dict(visible=True)),
    title=f'Performance Profile for Store {selected_store}'
)
st.plotly_chart(fig)

# Footer
st.markdown("---")
st.markdown("**Business Insights:** This dashboard provides a comprehensive view of branch performance, enabling data-driven decisions for retail optimization.")
st.markdown("**Conclusion:** By leveraging AI and ML, businesses can benchmark performance, identify improvement areas, and simulate future scenarios for strategic planning.")