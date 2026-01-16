#!/usr/bin/env python3
"""
Random Forest Model for Restoration Analysis

The main ML part of my project. Uses Random Forest to predict what NDVI *should* be 
based on climate data, then compares that to actual NDVI to find restoration opportunities.

Basic idea:
1. Train RF model on climate -> NDVI relationship 
2. Predict expected NDVI for each area
3. Compare predicted vs actual = find underperforming areas
4. Those are the spots that could benefit from restoration

Random Forest works well for this because it handles the non-linear climate relationships
and doesn't need much feature engineering. Tried neural nets but RF was simpler and just as good.
"""

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import seaborn as sns
import json
import warnings
from datetime import datetime

# Suppress sklearn warnings for cleaner output
warnings.filterwarnings('ignore', category=UserWarning)

def load_config(config_path="config/config.json"):
    """Load pipeline configuration from JSON file."""
    with open(config_path, 'r') as f:
        return json.load(f)

config = load_config()
print(f"🤖 ML Analysis Engine v1.0 - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
print(f"📈 Training period: {config['time_periods']['model_training']['training_years']}")
print(f"📊 Audit period: {config['time_periods']['model_training']['audit_years']}")

# Load data using filename from config
df = pd.read_csv(f"data/{config['project_settings']['output_filename']}")

# Encode regions to numbers
df["Region_ID"] = df["Region"].astype('category').cat.codes

# Define feature/target or Input/output
features = ['Temperature', 'Precipitation', 'Humidity', 'SoilMoisture', 'Region_ID']
target = 'NDVI'

# DO THE SPLITS using config
training_years = config["time_periods"]["model_training"]["training_years"]
audit_years = config["time_periods"]["model_training"]["audit_years"]

train_df = df[df['Year'].isin(training_years)]
audit_df = df[df['Year'].isin(audit_years)]

X_train = train_df[features]
y_train = train_df[target]

X_audit = audit_df[features]
y_actual = audit_df[target]

print(f"Baseline Data: {len(X_train)} rows ({min(training_years)}-{max(training_years)})")
print(f"Audit Data: {len(X_audit)} rows ({min(audit_years)}-{max(audit_years)})")

### Model training ###
# Define search space
param_grid = {
    'n_estimators': [50, 100, 200],    # Number of trees
    'max_depth': [3, 5, 7, 10],        # How deep each tree can go
    'min_samples_split': [2, 5],       # Minimum data points to make a decision
    'random_state': [42]               # Ensures results are repeatable
}

# Initialize the Base Model
rf = RandomForestRegressor()

# Set up grid search (a cv of 5 = 5-fold cross validation)
grid_search = GridSearchCV(
    estimator=rf, 
    param_grid=param_grid, 
    cv=5, 
    scoring='neg_mean_absolute_error',
    verbose=1 # This prints the progress so you know it's working
)

# Run the search
print("Starting Hyperparameter Tuning Tournament...")
grid_search.fit(X_train, y_train)

# Extract winner
best_rf = grid_search.best_estimator_
print(f"\n🏆 Best Parameters Found: {grid_search.best_params_}")

# Validate winner on training data
y_pred_train = best_rf.predict(X_train)

r2 = r2_score(y_train, y_pred_train)
mae = mean_absolute_error(y_train, y_pred_train)

print(f"Model Performance (Baseline Period):")
print(f"R² Score: {r2:.3f}") # Closer to 1.0 is better
print(f"Mean Absolute Error: {mae:.4f} NDVI units")

# Create a DataFrame to pair names with their importance scores
importances = pd.DataFrame({
    'Feature': features,
    'Importance': best_rf.feature_importances_
})

# Sort from highest to lowest
importances = importances.sort_values(by='Importance', ascending=False)

# Professional Visualization
plt.figure(figsize=(10, 6))
plt.barh(importances['Feature'], importances['Importance'], color='skyblue')
plt.xlabel('Importance Score (0 to 1.0)')
plt.title('Danish Agricultural Audit: Feature Importance')
plt.gca().invert_yaxis() # Highest importance at the top
plt.grid(axis='x', linestyle='--', alpha=0.7)
plt.show()

print(importances)

# Predict what the NDVI 'should' have been (Climate Potential)
y_pred_potential = best_rf.predict(X_audit)

# Attach these back to our audit dataframe for analysis
audit_df = audit_df.copy()
audit_df['Predicted_Potential'] = y_pred_potential
audit_df['Efficiency_Gap'] = audit_df['NDVI'] - audit_df['Predicted_Potential']

# Create the Opportunity Ranking (Mean Gap)
ranking = audit_df.groupby('Region')['Efficiency_Gap'].mean().sort_values(ascending=True)

print("--- 🗺️ RESTORATION OPPORTUNITY RANKING ---")
for i, (region, gap) in enumerate(ranking.items(), 1):
    status = "🔴 HIGH PRIORITY (Large Gap)" if gap < -0.02 else "🟢 RESILIENT (Small Gap)"
    print(f"{i}. {region}: {gap:.4f} {status}")
    
# Identify our two extremes
target_region = ranking.index[0]  # Most negative
resilient_region = ranking.index[-1] # Least negative

# Set up matplotlib to work in container environment
plt.switch_backend('Agg')
sns.set_style("whitegrid")
sns.set_palette("husl")

def plot_gap(region_name, ax):
    subset = audit_df[audit_df['Region'] == region_name]
    sns.lineplot(x='Year', y='NDVI', data=subset, label='Actual (Satellite)', marker='o', ax=ax, color='blue')
    sns.lineplot(x='Year', y='Predicted_Potential', data=subset, label='Potential (Climate)', linestyle='--', ax=ax, color='red')
    
    # Fill the gap (The Opportunity Area)
    ax.fill_between(subset['Year'], subset['NDVI'], subset['Predicted_Potential'], 
                    where=(subset['Predicted_Potential'] > subset['NDVI']),
                    color='red', alpha=0.1, interpolate=True)
    ax.set_title(f"Gap Analysis: {region_name}")
    ax.set_ylabel("NDVI")

# Create gap analysis plots
print("📊 Generating restoration gap analysis visualizations...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
plot_gap(target_region, ax1)
plot_gap(resilient_region, ax2)
plt.tight_layout()
plt.savefig('data/restoration_gap_analysis.png', dpi=300, bbox_inches='tight')
plt.close()

# Create feature importance plot
print("📊 Generating feature importance visualization...")
feature_names = ['Temperature', 'Precipitation', 'Humidity', 'SoilMoisture', 'Region_ID']
importance_df = pd.DataFrame({
    'Feature': feature_names,
    'Importance': best_rf.feature_importances_
}).sort_values('Importance', ascending=True)

plt.figure(figsize=(10, 6))
sns.barplot(data=importance_df, x='Importance', y='Feature', palette='viridis')
plt.title('Random Forest Feature Importance\nDriving Agricultural Restoration Potential')
plt.xlabel('Importance Score')
plt.tight_layout()
plt.savefig('data/feature_importance.png', dpi=300, bbox_inches='tight')
plt.close()

# Create regional comparison plot
print("📊 Generating regional restoration ranking visualization...")
ranking_df = pd.DataFrame({
    'Region': ranking.index,
    'Restoration_Gap': ranking.values
})

plt.figure(figsize=(12, 6))
colors = ['green' if gap > -0.01 else 'orange' for gap in ranking_df['Restoration_Gap']]
sns.barplot(data=ranking_df, x='Region', y='Restoration_Gap', palette=colors)
plt.title('Regional Restoration Priority Ranking\nNegative = Higher Priority')
plt.ylabel('NDVI Efficiency Gap')
plt.xticks(rotation=45, ha='right')
plt.axhline(y=0, color='black', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.savefig('data/regional_ranking.png', dpi=300, bbox_inches='tight')
plt.close()

print("📊 All visualizations saved to data/ directory")
print("   - restoration_gap_analysis.png")
print("   - feature_importance.png")  
print("   - regional_ranking.png")