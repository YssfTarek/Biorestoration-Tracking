#!/usr/bin/env nextflow
/*
 * Danish Agricultural Restoration Pipeline
 * 
 * Started this as a side project after reading about Denmark's green transition goals
 * Combines my interest in satellite data with practical environmental applications
 * 
 * Built this incrementally:
 * 1. First got GEE working (took forever to figure out auth!)
 * 2. Added the cleaning step after finding data quality issues
 * 3. ML part was fun - Random Forest worked better than I expected
 * 
 * TODO: Maybe add more regions later, possibly expand to other Nordic countries
 * NOTE: The docker paths are hardcoded for now - should fix that eventually
 */

nextflow.enable.dsl = 2

// Data collection - this part talks to Google Earth Engine
process COLLECT_DATA {
    tag "Getting satellite data"
    
    script:
    """
    echo "📡 Starting data collection from GEE..."
    cd '/Users/youssef/Documents/Upwork Portfolio/Euro Biorestoration Suitability Index/Danish-Biorestoration-Pipeline'
    docker run --rm \
      -v "\$(pwd)/data:/app/data" \
      -v "\$(pwd)/config:/app/config" \
      -v "\$HOME/.config/earthengine:/root/.config/earthengine" \
      code-data-collector:latest
    echo "Done with data collection"
    """
}

// Clean up the data - found some missing values that needed handling
process CLEAN_DATA {
    tag "Data cleanup"
    
    script:
    """
    echo "🧽 Running data cleaning..."
    cd '/Users/youssef/Documents/Upwork Portfolio/Euro Biorestoration Suitability Index/Danish-Biorestoration-Pipeline'
    docker run --rm \
      -v "\$(pwd)/data:/app/data" \
      -v "\$(pwd)/config:/app/config" \
      code-data-cleaner:latest
    echo "Data should be clean now"
    """
}

// The ML magic happens here
process ANALYZE_DATA {
    tag "Running analysis"
    
    script:
    """
    echo "🔬 Starting the analysis..."
    cd '/Users/youssef/Documents/Upwork Portfolio/Euro Biorestoration Suitability Index/Danish-Biorestoration-Pipeline'
    docker run --rm \
      -v "\$(pwd)/data:/app/data" \
      -v "\$(pwd)/config:/app/config" \
      code-ml-analyzer:latest
    echo "Analysis complete - check the results!"
    """
}

workflow {
    println """
    ╔═══════════════════════════════════════════════════════════╗
    ║          Danish Restoration Analysis Pipeline             ║
    ║               Running the whole pipeline...               ║
    ╚═══════════════════════════════════════════════════════════╝
    
    🌍 Processing satellite data for Danish agricultural areas
    📊 This will take a while... go grab some coffee ☕
    🎯 Generating actionable insights for sustainable agriculture planning
    """
    
    COLLECT_DATA() 
    | CLEAN_DATA
    | ANALYZE_DATA
    
    workflow.onComplete {
        println """
        
        🎉 Pipeline execution completed!
        📈 Results available in the data directory
        💡 Check the analysis output for restoration recommendations
        """
    }
}