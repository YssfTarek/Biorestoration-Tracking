# Danish Agricultural Restoration Pipeline

> My take on using satellite data + ML to find restoration opportunities in Danish agriculture

[![Nextflow](https://img.shields.io/badge/Nextflow-Pipeline-brightgreen.svg)](https://www.nextflow.io/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Google Earth Engine](https://img.shields.io/badge/Google%20Earth%20Engine-Satellite%20Data-orange.svg)](https://earthengine.google.com/)

## What's This About? 

I built this pipeline to analyze agricultural areas in Denmark and figure out where restoration efforts might have the biggest impact. The basic idea is pretty simple:

1. Get satellite data (NDVI) and climate data for different regions
2. Use a Random Forest model to predict what NDVI *should* be based on climate
3. Compare predicted vs actual - big gaps suggest restoration opportunities
4. Rank areas by their potential for improvement

Started this as a side project but it grew into something more comprehensive. The whole thing runs in Docker containers orchestrated by Nextflow, so it's portable and fairly automated.

## How It Works

```
📡 Google Earth Engine → 🧹 Data Cleanup → 🧠 ML Model → 📊 Results
     ↓                      ↓               ↓            ↓
 MODIS NDVI            Fill missing      Random Forest   Restoration
 ERA5 Climate          values with       predictions     rankings
 ESA WorldCover        regional medians  + gap analysis  + reports
```
- **Orchestration**: Nextflow workflow management
- **Containerization**: Docker for reproducible execution  
- **Data Sources**: Google Earth Engine API
- **ML Framework**: Scikit-learn Random Forest
- **Languages**: Python 3.11, Groovy (Nextflow DSL2)

## 📊 Data Sources

| Dataset | Source | Purpose | Temporal Range |
|---------|--------|---------|----------------|
| **NDVI** | MODIS/061/MOD13Q1 | Vegetation health monitoring | 2014-2024 |
| **Climate** | ECMWF/ERA5_LAND/MONTHLY_AGGR | Temperature, precipitation, humidity, soil moisture | 2014-2024 |
| **Land Cover** | ESA/WorldCover/v200 | Cropland classification mask | Current |

## 🎯 Study Regions

Four strategically selected Danish agricultural regions representing diverse soil types and climate conditions:

- **West Jutland Sandy** (8.98°E, 56.13°N) - Sandy soils, coastal climate
- **South Jutland Clay** (9.30°E, 55.20°N) - Clay soils, continental influence  
- **Funen Garden** (10.38°E, 55.40°N) - Fertile soils, moderate climate
- **West Zealand Urban** (11.50°E, 55.60°N) - Peri-urban agriculture

## 🚀 Quick Start

### Prerequisites
- Docker Desktop
- Nextflow (>= 22.x)
- Google Earth Engine account with authentication

### 1. Clone & Setup
```bash
git clone <repository-url>
cd Euro-Biorestoration-Suitability-Index
```

### 2. Google Earth Engine Authentication
```bash
# Install Earth Engine API
pip install earthengine-api

# Authenticate (opens browser)
earthengine authenticate
```

### 3. Run Pipeline
```bash
# Execute complete pipeline
nextflow run main.nf

# Resume from failure point
nextflow run main.nf -resume
```

## ⚙️ Configuration

The pipeline is configured through `config/config.json`:

```json
{
  \"project_settings\": {
    \"gee_project\": \"your-gee-project\",
    \"output_filename\": \"Denmark_agri_audit.csv\",
    \"buffer_distance_km\": 50
  },
  \"regions\": {
    \"Region_Name\": [longitude, latitude]
  },
  \"time_periods\": {
    \"data_collection\": {
      \"start_year\": 2014,
      \"end_year\": 2024  
    },
    \"model_training\": {
      \"training_years\": [2014, 2015, 2016, 2017, 2018, 2019],
      \"audit_years\": [2020, 2021, 2022, 2023, 2024]
    }
  }
}
```

## 📈 Methodology

### 1. Data Collection
- Extracts median NDVI values for each region/year using 50km buffers
- Collects corresponding climate variables (temperature, precipitation, humidity, soil moisture)
- Applies cropland mask using ESA WorldCover classification

### 2. Data Quality Assurance  
- Regional median imputation for missing values
- Statistical validation and outlier detection
- Completeness assessment and quality metrics

### 3. Machine Learning Analysis
- **Model**: Random Forest Regressor with hyperparameter optimization
- **Features**: Climate variables (temperature, precipitation, humidity, soil moisture, region ID)
- **Target**: Vegetation index (NDVI)
- **Validation**: 5-fold cross-validation with temporal split
- **Output**: Climate potential predictions and efficiency gap calculations

### 4. Restoration Opportunity Assessment
- **Efficiency Gap** = Actual NDVI - Predicted Climate Potential
- **Ranking**: Regions ranked by mean efficiency gap (most negative = highest priority)
- **Temporal Analysis**: Year-over-year performance trends

## 📊 Sample Results

```
--- 🗺️ RESTORATION OPPORTUNITY RANKING ---
1. West_Zealand_Urban: -0.0144 🔴 HIGH PRIORITY (Large Gap)
2. Funen_Garden: -0.0055 🟡 MODERATE PRIORITY  
3. West_Jutland_Sandy: -0.0042 🟢 RESILIENT (Small Gap)
4. South_Jutland_Clay: 0.0020 🟢 OUTPERFORMING
```

## 📁 Project Structure

```
├── main.nf                    # Nextflow pipeline definition
├── nextflow.config           # Pipeline configuration  
├── config/
│   ├── config.json          # Main configuration file
│   └── config-quick-test.json # Testing configuration
├── containers/              # Docker containerized services
│   ├── data-collector/      # Google Earth Engine integration
│   ├── data-cleaner/        # Data quality assurance
│   └── ml-analyzer/         # Machine learning analysis
├── data/                    # Generated datasets
├── reports/                 # Nextflow execution reports
└── docs/                    # Additional documentation
```

## 🐳 Container Architecture

### Data Collector (`code-data-collector:latest`)
- **Purpose**: Satellite data acquisition from Google Earth Engine
- **Key Dependencies**: `earthengine-api`, `pandas`, `numpy`
- **Output**: Raw environmental dataset (CSV)

### Data Cleaner (`code-data-cleaner:latest`)  
- **Purpose**: Data validation and statistical cleaning
- **Key Dependencies**: `pandas`, `numpy`
- **Output**: Quality-assured dataset

### ML Analyzer (`code-ml-analyzer:latest`)
- **Purpose**: Random Forest modeling and gap analysis  
- **Key Dependencies**: `scikit-learn`, `matplotlib`, `seaborn`
- **Output**: Restoration opportunity rankings and visualizations

## 📈 Performance Metrics

- **Model Accuracy**: R² = 0.931 (93.1% variance explained)
- **Mean Absolute Error**: 0.0041 NDVI units
- **Data Coverage**: 44 region-year observations (2014-2024)
- **Processing Time**: ~5 minutes for complete pipeline

## 🔬 Scientific Applications

### Environmental Consulting
- **Site Assessment**: Quantitative evaluation of restoration potential
- **Intervention Planning**: Data-driven prioritization of conservation efforts
- **Impact Monitoring**: Baseline establishment for restoration projects

### Agricultural Planning
- **Productivity Analysis**: Identification of underperforming agricultural areas
- **Climate Adaptation**: Assessment of climate-vegetation relationships
- **Sustainable Intensification**: Optimization of land use strategies

### Policy Support
- **Subsidy Allocation**: Evidence-based distribution of agricultural support
- **Environmental Targets**: Quantitative tracking of sustainability goals
- **Regional Planning**: Spatial prioritization for green initiatives

## 🛠️ Development Setup

### Local Development
```bash
# Build containers
docker build containers/data-collector -t code-data-collector:latest
docker build containers/data-cleaner -t code-data-cleaner:latest  
docker build containers/ml-analyzer -t code-ml-analyzer:latest

# Test individual components
docker run --rm -v $(pwd)/data:/app/data -v $(pwd)/config:/app/config code-data-cleaner:latest
```

### Testing
```bash
# Quick test with reduced dataset
cp config/config-quick-test.json config/config.json
nextflow run main.nf
```

## 📊 Output Files

- **`data/Denmark_agri_audit.csv`**: Complete environmental dataset
- **Feature importance plots**: Variable significance rankings  
- **Gap analysis charts**: Restoration opportunity visualizations
- **`reports/`**: Nextflow execution reports and timeline

## 🔮 Future Enhancements

- **Multi-country expansion**: Extend beyond Danish regions
- **Real-time monitoring**: Integration with live satellite feeds  
- **Economic modeling**: Cost-benefit analysis for restoration interventions
- **Web dashboard**: Interactive visualization platform
- **Cloud deployment**: Scalable execution on AWS/GCP

## 🤝 Contributing

This project demonstrates enterprise-level geospatial data science capabilities. For collaboration opportunities or consulting inquiries, please reach out.

## 📄 License

This project is developed for portfolio demonstration purposes. Commercial applications require separate licensing agreements.

## 🙏 Acknowledgments

- **Google Earth Engine**: For providing access to satellite data archives
- **ECMWF**: For ERA5 climate reanalysis data
- **ESA**: For WorldCover land use classification
- **Nextflow**: For robust scientific workflow management

---

**Author**: Youssef | **Portfolio Project** | **Environmental Data Science**