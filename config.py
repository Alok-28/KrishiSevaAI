"""
Configuration file for KrishiSeva AI
Update the paths below to match your system
"""

import os

# ======================================================
# FILE PATHS - UPDATE THESE
# ======================================================

# Disease Database
# Example: r"C:\Users\YourName\Documents\Disease Dataset.xlsx"
DISEASE_DATABASE_PATH = r"your_file_path"

# Scheme Database
# Example: r"C:\Users\YourName\Documents\Maharashtra-Central-Farmer-Schemes-Full-Huge-Dataset-with-Districts.xlsx"
SCHEME_DATABASE_PATH = r"your_file_path"

# Crop Planning Database
# Example: r"C:\Users\YourName\Documents\update-crop.xlsx"
CROP_PLANNING_PATH = r"your_file_path"

# ======================================================
# AI MODEL SETTINGS
# ======================================================

# Ollama model to use
OLLAMA_MODEL = "llama3"

# Sentence transformer model for embeddings
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ======================================================
# WEATHER API SETTINGS
# ======================================================

# OpenWeatherMap API Key
# Get your free API key from: https://openweathermap.org/api
# Option 1: Set directly here
# Option 2: Set as environment variable WEATHER_API_KEY
WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY', 'your_openweathermap_api_key_here')

# Weather API base URL
WEATHER_API_BASE_URL = "http://api.openweathermap.org/data/2.5"

# ======================================================
# SEARCH SETTINGS
# ======================================================

# Number of top results to return in searches
TOP_K_RESULTS = 5

# Minimum confidence threshold for matches (0.0 to 1.0)
MIN_CONFIDENCE = 0.3

# ======================================================
# DISPLAY SETTINGS
# ======================================================

# Enable colored output (requires colorama package)
ENABLE_COLORS = False

# Show confidence scores in results
SHOW_CONFIDENCE = True

# ======================================================
# VALIDATION
# ======================================================

def validate_paths():
    """Validate that required files exist"""
    errors = []
    
    if not os.path.exists(DISEASE_DATABASE_PATH):
        errors.append(f"Disease database not found: {DISEASE_DATABASE_PATH}")
    
    if not os.path.exists(SCHEME_DATABASE_PATH):
        errors.append(f"Scheme database not found: {SCHEME_DATABASE_PATH}")
    
    return errors

def get_config_info():
    """Get configuration information"""
    info = {
        'disease_db': DISEASE_DATABASE_PATH,
        'scheme_db': SCHEME_DATABASE_PATH,
        'ollama_model': OLLAMA_MODEL,
        'embedding_model': EMBEDDING_MODEL,
        'top_k': TOP_K_RESULTS,
        'min_confidence': MIN_CONFIDENCE
    }
    return info

# ======================================================
# HELPER FUNCTIONS
# ======================================================

def print_config():
    """Print current configuration"""
    print("\n" + "="*60)
    print("KRISHISEVA AI - CONFIGURATION")
    print("="*60)
    print(f"\n📁 Disease Database: {DISEASE_DATABASE_PATH}")
    print(f"📁 Scheme Database: {SCHEME_DATABASE_PATH}")
    print(f"\n🤖 AI Model: {OLLAMA_MODEL}")
    print(f"🔍 Embedding Model: {EMBEDDING_MODEL}")
    print(f"\n⚙️  Top Results: {TOP_K_RESULTS}")
    print(f"⚙️  Min Confidence: {MIN_CONFIDENCE}")
    print("="*60 + "\n")

if __name__ == "__main__":
    print_config()
    
    # Validate paths
    errors = validate_paths()
    if errors:
        print("⚠️  CONFIGURATION ERRORS:")
        for error in errors:
            print(f"  ❌ {error}")
        print("\n💡 Please update the paths in config.py")
    else:
        print("✅ All configuration paths are valid!")
