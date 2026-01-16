#!/usr/bin/env python3
"""
Danish Agricultural Data Collector

Started building this after getting frustrated with manual GEE downloads.
Automates the tedious parts of satellite data collection for my restoration analysis.

The code pulls NDVI from MODIS and weather data from ERA5 for 4 Danish regions
I picked these regions based on different soil types - wanted good coverage.

Note: Had to add sleep() calls because GEE sometimes gets grumpy with rapid requests
TODO: Add retry logic for when GEE is having a bad day
"""

import ee
import os
import pandas as pd
import math
import time 
import json
from datetime import datetime

def load_config(config_path="config/config.json"):
    """Load the JSON config - keeps all the settings in one place"""
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        raise Exception(f"Configuration file not found: {config_path}")

config = load_config()
print(f"📊 Loaded configuration for {len(config['regions'])} regions")

# Start EE auth
try:
    #ee.Authenticate()
    ee.Initialize(project=config["project_settings"]["gee_project"])
    print("Successfully Initialized Google Earth Engine")
    
except Exception as e:
    print(f"Ugh, config loading failed: {e}")
    
# Define regions from config - these 4 regions give good coverage of Danish soil types
regions_coords = config["regions"]

# Create circular buffers around each point (learned this the hard way - squares miss edge effects)
rois = {}
buffer_distance = config["project_settings"]["buffer_distance_km"] * 1000  # Convert km to meters

for name, coords in regions_coords.items():
    geom = ee.Geometry.Point(coords).buffer(buffer_distance)
    rois[name] = geom
    
# Load land cover mask using config
worldcover = ee.ImageCollection(config["data_sources"]["landcover_collection"]).first()

# Apply cropland mask using config class
cropland_mask = worldcover.select('Map').eq(config["data_sources"]["cropland_class"])

print("✅ ROI's and cropland mask are ready")

all_results = []
# Use years from config - processing 2014-2024 data
years = range(config["time_periods"]["data_collection"]["start_year"], 
              config["time_periods"]["data_collection"]["end_year"] + 1)

print(f"🚀 Starting the big data pull for {len(regions_coords)} regions over {len(years)} years...")
print("This is gonna take a while... GEE isn't super fast")

def get_stats_for_year_region(year, region_name, roi_geom, mask):
    """Get all the satellite data for one year/region combo"""
    start_date = ee.Date.fromYMD(year, 1, 1)
    end_date = ee.Date.fromYMD(year, 12, 31)
    
    # Get NDVI from MODIS - using median because it handles clouds better than mean
    ndvi = ee.ImageCollection(config["data_sources"]["ndvi_collection"]) \
        .filterDate(start_date, end_date) \
        .select('NDVI') \
        .median() \
        .updateMask(mask)
        
    # Get climate data - this part was tricky to get right
    weather = ee.ImageCollection(config["data_sources"]["weather_collection"]) \
        .filterDate(start_date, end_date) \
        .median()
        
    # Combine ndvi and weather
    combined = ndvi.addBands(weather.select([
        'temperature_2m',
        'total_precipitation_sum',
        'volumetric_soil_water_layer_1',
        'dewpoint_temperature_2m'
    ]))
    
    # Zonal stats (reduce pixels to single number)
    stats = combined.reduceRegion(
        reducer = ee.Reducer.median(),
        geometry = roi_geom,
        scale = 500,
        maxPixels = 1e9
    ).getInfo()
    
    return stats

for year in years:
    for name, roi in rois.items():
        try:
            raw_data = get_stats_for_year_region(year, name, roi, cropland_mask)
            # Normalize NDVI to 0-1 scale
            ndvi_scaled = raw_data.get('NDVI') * 0.0001 if raw_data.get('NDVI') else None

            # Convert K to celsius
            temp_c = raw_data.get('temperature_2m') - 273.15 if raw_data.get("temperature_2m") else None
            dew_c = raw_data.get('dewpoint_temperature_2m') - 273.15 if raw_data.get('dewpoint_temperature_2m') else None
            
            # Relative humidity using Magnus
            rh = None
            if temp_c and dew_c:
                rh = 100 * (math.exp((17.625 * dew_c) / (243.04 + dew_c)) / 
                            math.exp((17.625 * temp_c) / (243.04 + temp_c)))
                
            # Consolidate
            all_results.append({
                'Year': year,
                'Region': name,
                'NDVI': ndvi_scaled,
                'Precipitation': raw_data.get('total_precipitation_sum') * 1000, # m to mm
                'Temperature': temp_c,
                'Humidity': rh,
                'SoilMoisture': raw_data.get('volumetric_soil_water_layer_1')
            })
            
            print(f"Saved: {year} - {name}")
            
        except Exception as e:
            print(f"Error in {year} {name}: {e}")
            
        # Sleep to avoid rate limit on GEE
        time.sleep(0.5)

df = pd.DataFrame(all_results)

# Save with filename from config
output_filename = f"data/{config['project_settings']['output_filename']}"
df.to_csv(output_filename, index=False)
print(f"\n🎉 Audit complete! File saved as '{output_filename}'")