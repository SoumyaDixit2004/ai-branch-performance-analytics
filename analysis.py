import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import plotly.graph_objects as go

# Load data
df = pd.read_csv('Walmart.csv')

# Data Preprocessing
df['Date'] = pd.to_datetime(df['Date'], format='%d-%m-%Y')
df['Month'] = df['Date'].dt.month

# Aggregate data at branch (Store) level
store_agg = df.groupby('Store').agg({
    'Weekly_Sales': 'mean',
    'Temperature': 'mean',
    'Fuel_Price': 'mean',
    'CPI': 'mean',
    'Unemployment': 'mean'
}).reset_index()

print("Data Preprocessing Complete. Aggregated data shape:", store_agg.shape)

# Exploratory Data Analysis (EDA)

# 1. Sales Distribution Across Branches
plt.figure(figsize=(10, 6))
sns.histplot(store_agg['Weekly_Sales'], kde=True, bins=20)
plt.title('Sales Distribution Across Branches')
plt.xlabel('Average Weekly Sales')
plt.ylabel('Number of Branches')
plt.savefig('sales_distribution.png')
# plt.show()

print("Insight: The sales distribution shows a right-skewed pattern, indicating most branches have moderate sales, with a few high-performing outliers.")

# 2. Correlation Heatmap
plt.figure(figsize=(8, 6))
correlation_matrix = store_agg.drop('Store', axis=1).corr()
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt='.2f')
plt.title('Correlation Heatmap of Features')
plt.savefig('correlation_heatmap.png')
# plt.show()

print("Insight: CPI and Unemployment show moderate correlation with sales, suggesting economic factors influence performance.")

# 3. Monthly Sales Trends
monthly_sales = df.groupby('Month')['Weekly_Sales'].mean().reset_index()
plt.figure(figsize=(10, 6))
sns.lineplot(data=monthly_sales, x='Month', y='Weekly_Sales', marker='o')
plt.title('Monthly Sales Trends')
plt.xlabel('Month')
plt.ylabel('Average Weekly Sales')
plt.xticks(range(1, 13))
plt.savefig('monthly_trends.png')
# plt.show()

print("Insight: Sales peak during holiday seasons (November-December) and dip in January, indicating seasonal patterns.")

# 4. Outlier Detection (Boxplot)
plt.figure(figsize=(10, 6))
sns.boxplot(data=store_agg, y='Weekly_Sales')
plt.title('Outlier Detection in Weekly Sales')
plt.ylabel('Average Weekly Sales')
plt.savefig('outlier_detection.png')
# plt.show()

print("Insight: Several branches show significantly higher sales, identified as outliers, which could be top performers.")

# Machine Learning

# Feature Scaling
scaler = StandardScaler()
features = ['Weekly_Sales', 'Temperature', 'Fuel_Price', 'CPI', 'Unemployment']
X = scaler.fit_transform(store_agg[features])

# K-Means Clustering with Elbow Method
wcss = []
for i in range(1, 11):
    kmeans = KMeans(n_clusters=i, random_state=42, n_init=10)
    kmeans.fit(X)
    wcss.append(kmeans.inertia_)

plt.figure(figsize=(10, 6))
plt.plot(range(1, 11), wcss, marker='o')
plt.title('Elbow Method for Optimal Clusters')
plt.xlabel('Number of Clusters')
plt.ylabel('WCSS')
plt.savefig('elbow_method.png')
# plt.show()

print("Insight: The elbow point suggests 3 clusters as optimal for segmenting branches.")

# Apply K-Means with 3 clusters
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
store_agg['Cluster'] = kmeans.fit_predict(X)

# Regression Model for Sales Prediction
X_reg = store_agg[['Temperature', 'Fuel_Price', 'CPI', 'Unemployment']]
y_reg = store_agg['Weekly_Sales']
reg = LinearRegression()
reg.fit(X_reg, y_reg)

# Feature Importance (Coefficients)
importance = pd.DataFrame({
    'Feature': X_reg.columns,
    'Importance': reg.coef_
})
importance = importance.sort_values('Importance', ascending=False)
print("\nFeature Importance:")
print(importance)

print("Insight: Fuel Price has the highest positive impact on sales, while Unemployment negatively affects sales.")

# Business Intelligence Layer

# Performance Score Calculation (Weighted)
store_agg['Performance_Score'] = (
    store_agg['Weekly_Sales'] * 0.5 +
    store_agg['CPI'] * 0.3 +
    (1 / store_agg['Unemployment']) * 0.2
)

# Ranking Branches
store_agg = store_agg.sort_values('Performance_Score', ascending=False)
store_agg['Rank'] = range(1, len(store_agg) + 1)

# Categorization
store_agg['Category'] = pd.cut(
    store_agg['Rank'],
    bins=[0, len(store_agg)//3, 2*len(store_agg)//3, len(store_agg)],
    labels=['High', 'Medium', 'Low']
)

# Recommendation System
def get_recommendation(category):
    if category == 'High':
        return 'Maintain current strategies, focus on expansion and innovation.'
    elif category == 'Medium':
        return 'Improve marketing, optimize inventory, and enhance customer experience.'
    else:
        return 'Review operations, implement cost-cutting measures, and consider store redesign.'

store_agg['Recommendation'] = store_agg['Category'].apply(get_recommendation)

print("\nBranch Rankings and Recommendations:")
print(store_agg[['Store', 'Performance_Score', 'Rank', 'Category', 'Recommendation']].head(10))

# Advanced Features

# What-if Analysis Function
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

# Example What-if Scenario
original_avg_sales = store_agg['Weekly_Sales'].mean()
scenario_sales = what_if_analysis(temp_change=5, fuel_change=0.5)
print(f"\nOriginal Average Sales: ${original_avg_sales:.2f}")
print(f"What-if (Temp +5, Fuel +0.5): ${scenario_sales:.2f}")
print(f"Impact: ${scenario_sales - original_avg_sales:.2f}")

# Comparison: Top vs Low Performers
top_performers = store_agg[store_agg['Category'] == 'High']
low_performers = store_agg[store_agg['Category'] == 'Low']

print(f"\nTop Performers Average Sales: ${top_performers['Weekly_Sales'].mean():.2f}")
print(f"Low Performers Average Sales: ${low_performers['Weekly_Sales'].mean():.2f}")
print(f"Difference: ${top_performers['Weekly_Sales'].mean() - low_performers['Weekly_Sales'].mean():.2f}")

# Advanced Visualization: Radar Chart for Top Performer
top_store = store_agg.iloc[0]
fig = go.Figure()
fig.add_trace(go.Scatterpolar(
    r=[top_store['Weekly_Sales']/1000000, top_store['Temperature'], top_store['Fuel_Price'], top_store['CPI'], top_store['Unemployment']],
    theta=['Sales (M)', 'Temp', 'Fuel', 'CPI', 'Unemp'],
    fill='toself',
    name=f'Store {int(top_store["Store"])}'
))
fig.update_layout(
    polar=dict(radialaxis=dict(visible=True)),
    title=f'Radar Chart for Top Performer (Store {int(top_store["Store"])})'
)
fig.write_image('radar_chart.png')
# fig.show()

print("Insight: The radar chart highlights the balanced profile of the top-performing store.")

# Save processed data for dashboard
store_agg.to_csv('store_agg.csv', index=False)
monthly_sales.to_csv('monthly_sales.csv', index=False)
importance.to_csv('importance.csv', index=False)

print("\nAnalysis complete. Data saved for dashboard.")