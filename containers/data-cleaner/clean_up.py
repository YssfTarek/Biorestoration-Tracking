#!/usr/bin/env python3
"""
Data Cleanup Script

This script cleans up the messy satellite data from GEE.
Some data points come in weird or missing, so I do basic cleaning here.

Uses median imputation by region because that made the most sense for this data
- tried mean first but outliers were messing things up
- regional medians preserve the local patterns better

TODO: Maybe add some outlier detection later, but for now this works fine
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime

def load_config(config_path="config/config.json"):
    """Load config file"""
    with open(config_path, 'r') as f:
        return json.load(f)

config = load_config()
print(f"🔧 Data Quality Module initialized - {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# Load the dataset using filename from config
df = pd.read_csv(f"data/{config['project_settings']['output_filename']}")

print("🔍 Starting Data Quality Audit...")
print(f"Dataset Shape: {df.shape}")
print("\nMissing Values by Column:")
print(df.isnull().sum())

# Show data completeness by region and year
print("\n📊 Data Completeness by Region:")
completeness = df.groupby('Region').apply(lambda x: x.isnull().sum() / len(x) * 100)
print(completeness)

# Fill missing data using regional medians (my preferred approach)
def regional_imputation(df, column):
    """Fill missing values using median from the same region
    
    I tried different approaches but this works best for this dataset
    """
    for region in df['Region'].unique():
        region_mask = df['Region'] == region
        median_value = df[region_mask][column].median()
        
        if not np.isnan(median_value):
            df.loc[region_mask, column] = df.loc[region_mask, column].fillna(median_value)
        else:
            # fallback to global median if region has no data (rare but happens)
            global_median = df[column].median()
            df.loc[region_mask, column] = df.loc[region_mask, column].fillna(global_median)
            print(f"⚠️  Had to use global median for {region} - {column}")  # debug info
    
    return df

# These are the variables we actually care about
environmental_vars = ['NDVI', 'Temperature', 'Precipitation', 'Humidity', 'SoilMoisture']

print("\n🧹 Cleaning up missing values...")
for var in environmental_vars:
    if df[var].isnull().sum() > 0:
        print(f"Fixing {var}: {df[var].isnull().sum()} missing values")
        df = regional_imputation(df, var)

# Validate the cleaning
print("\n✅ Post-Cleaning Validation:")
print("Missing Values by Column:")
print(df.isnull().sum())

# Basic quality checks
print("\n📈 Data Quality Summary:")
for var in environmental_vars:
    print(f"{var}: Range [{df[var].min():.3f}, {df[var].max():.3f}], Mean: {df[var].mean():.3f}")

# Save the cleaned dataset
output_filename = f"data/{config['project_settings']['output_filename']}"
df.to_csv(output_filename, index=False)
print(f"\n💾 Cleaned data saved to '{output_filename}'")
print("✨ Data cleaning complete!")