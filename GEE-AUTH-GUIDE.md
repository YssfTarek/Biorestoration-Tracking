# Google Earth Engine Authentication Guide

## Option 1: Authenticate on Host (Recommended)
```bash
# Install earthengine-api if not already installed
pip install earthengine-api

# Authenticate (will open browser)
earthengine authenticate

# Your credentials are saved to ~/.config/earthengine/
```

## Option 2: Authenticate in Container
```bash
# Run container interactively
docker run -it --rm -v "$HOME/.config/earthengine:/root/.config/earthengine" code-data-collector:latest bash

# Inside container, run:
earthengine authenticate

# Exit container
exit
```

## Option 3: Use Service Account (Production)
1. Create service account in Google Cloud Console
2. Download JSON key file
3. Set environment variable:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account-key.json"
   ```

## Test Your Authentication
```bash
# Quick test
python -c "import ee; ee.Initialize(); print('GEE authentication successful!')"
```

## Run the Pipeline
```bash
# Quick test (2 regions, 3 years)
cp config/config-quick-test.json config/config.json
./run-real-pipeline.sh

# Full test (4 regions, 11 years) 
cp config/config.json.backup config/config.json  # if you backed up original
./run-real-pipeline.sh
```