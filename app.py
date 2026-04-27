"""
KrishiSeva AI - Flask Web Application
Main backend API server
"""

from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import pandas as pd
import numpy as np
import ollama
import os
import sys
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import requests
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-in-production')
CORS(app)

# ======================================================
# GLOBAL VARIABLES & INITIALIZATION
# ======================================================

# Load configuration
try:
    from config import (
        DISEASE_DATABASE_PATH, SCHEME_DATABASE_PATH,
        OLLAMA_MODEL, EMBEDDING_MODEL, WEATHER_API_KEY,
        CROP_PLANNING_PATH
    )
except ImportError:
    DISEASE_DATABASE_PATH = "Disease Dataset.xlsx"
    SCHEME_DATABASE_PATH = "Maharashtra-Central-Farmer-Schemes-Full-Huge-Dataset-with-Districts.xlsx"
    CROP_PLANNING_PATH = "update_crop.xlsx"
    OLLAMA_MODEL = "llama3"
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    WEATHER_API_KEY = "YOUR_API_KEY_HERE"

# Initialize AI models
print("🤖 Loading AI models...")
embed_model = SentenceTransformer(EMBEDDING_MODEL)

# Load datasets
disease_data = None
scheme_sheets = {}
crop_planning_data = None
disease_embeddings = None
scheme_embeddings = None
scheme_metadata = []

def load_disease_data():
    """Load disease dataset"""
    global disease_data, disease_embeddings
    try:
        if os.path.exists(DISEASE_DATABASE_PATH):
            disease_data = pd.read_excel(DISEASE_DATABASE_PATH)
            disease_data.columns = disease_data.columns.str.strip()
            disease_data = disease_data.fillna("Not available")
            
            # Create embeddings
            search_corpus = (
                disease_data["Crop"].astype(str) + " " + 
                disease_data["Plant Part Affected"].astype(str) + " " + 
                disease_data["Detailed Symptoms"].astype(str)
            ).tolist()
            
            disease_embeddings = embed_model.encode(search_corpus)
            print(f"✅ Loaded {len(disease_data)} disease records")
            return True
    except Exception as e:
        print(f"⚠️ Error loading disease data: {e}")
    return False

def load_scheme_data():
    """Load scheme dataset"""
    global scheme_sheets, scheme_embeddings, scheme_metadata
    try:
        if os.path.exists(SCHEME_DATABASE_PATH):
            excel_file = pd.ExcelFile(SCHEME_DATABASE_PATH)
            
            for sheet_name in excel_file.sheet_names:
                scheme_sheets[sheet_name] = pd.read_excel(SCHEME_DATABASE_PATH, sheet_name=sheet_name)
                scheme_sheets[sheet_name].columns = scheme_sheets[sheet_name].columns.str.strip()
                scheme_sheets[sheet_name] = scheme_sheets[sheet_name].fillna("Not available")
            
            # Create embeddings
            corpus = []
            metadata = []
            
            for sheet_name in ['Central_Core', 'Central_Allied', 'Maharashtra_Core', 'Maharashtra_Horticulture', 'District_Schemes']:
                if sheet_name in scheme_sheets:
                    df = scheme_sheets[sheet_name]
                    for idx, row in df.iterrows():
                        text = f"{row['Scheme Name']} {row['Scheme Type']} {row['Purpose']} {row['Benefits']}"
                        corpus.append(text)
                        metadata.append({
                            'sheet': sheet_name,
                            'index': idx,
                            'scheme_name': row['Scheme Name']
                        })
            
            scheme_embeddings = embed_model.encode(corpus)
            scheme_metadata = metadata
            print(f"✅ Loaded {len(corpus)} scheme records")
            return True
    except Exception as e:
        print(f"⚠️ Error loading scheme data: {e}")
    return False

def load_crop_planning_data():
    """Load crop planning dataset"""
    global crop_planning_data
    try:
        if os.path.exists(CROP_PLANNING_PATH):
            crop_planning_data = pd.read_excel(CROP_PLANNING_PATH)
            crop_planning_data.columns = crop_planning_data.columns.str.strip()
            crop_planning_data = crop_planning_data.fillna("Not available")
            print(f"✅ Loaded {len(crop_planning_data)} crop planning records")
            return True
    except Exception as e:
        print(f"⚠️ Error loading crop planning data: {e}")
    return False

# Load data on startup
load_disease_data()
load_scheme_data()
load_crop_planning_data()

# ======================================================
# ROUTES - MAIN PAGES
# ======================================================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/disease')
def disease_page():
    """Disease diagnosis page"""
    return render_template('disease.html')

@app.route('/schemes')
def schemes_page():
    """Schemes information page"""
    return render_template('schemes.html')

@app.route('/weather')
def weather_page():
    """Weather advisory page"""
    return render_template('weather.html')

@app.route('/crop-planning')
def crop_planning_page():
    """Crop planning page"""
    return render_template('crop_planning.html')

# ======================================================
# API ROUTES - DISEASE DIAGNOSIS
# ======================================================

@app.route('/api/disease/diagnose', methods=['POST'])
def diagnose_disease():
    """Diagnose disease based on symptoms"""
    try:
        data = request.json
        crop = data.get('crop', '')
        plant_part = data.get('plant_part', '')
        symptoms = data.get('symptoms', '')
        
        if not crop or not symptoms:
            return jsonify({'error': 'Crop and symptoms are required'}), 400
        
        if disease_data is None or disease_embeddings is None:
            return jsonify({'error': 'Disease database not loaded'}), 500
        
        # Search for matching disease
        query = f"{crop} {plant_part} {symptoms}"
        query_embed = embed_model.encode([query])
        similarity = cosine_similarity(query_embed, disease_embeddings)
        
        idx = np.argmax(similarity)
        confidence = float(similarity[0][idx])
        row = disease_data.iloc[idx]
        
        # Get AI explanation
        context = (
            f"Crop: {row['Crop']}\n"
            f"Plant Part: {row['Plant Part Affected']}\n"
            f"Disease: {row['Disease Name']}\n"
            f"Symptoms: {row['Detailed Symptoms']}\n"
            f"Treatment: {row['Medically Verified Treatment']}\n"
            f"Prevention: {row['Prevention Methods']}"
        )
        
        prompt = f"You are an Agriculture Expert. Explain this disease and solution clearly to a farmer:\n\n{context}"
        
        try:
            ai_response = ollama.chat(
                model=OLLAMA_MODEL,
                messages=[{'role': 'user', 'content': prompt}],
                options={'temperature': 0.7}
            )['message']['content']
        except Exception as e:
            print(f"⚠️ Ollama AI Error: {e}")
            ai_response = f"""Based on the diagnosis, here's what you need to know:

**Disease Identified:** {row['Disease Name']}

**What's Happening:** This disease affects the {row['Plant Part Affected']} of your {row['Crop']} crop. The symptoms you're seeing are typical of this condition.

**Treatment:** {row['Medically Verified Treatment']}

**Prevention:** {row['Prevention Methods']}

**Important:** Follow the treatment recommendations carefully and monitor your crop regularly. If symptoms persist, consult with a local agricultural expert.

Note: AI-powered detailed explanation is currently unavailable. Please ensure Ollama is running for enhanced AI insights."""
        
        result = {
            'disease_name': row['Disease Name'],
            'crop': row['Crop'],
            'plant_part': row['Plant Part Affected'],
            'symptoms': row['Detailed Symptoms'],
            'treatment': row['Medically Verified Treatment'],
            'prevention': row['Prevention Methods'],
            'confidence': confidence,
            'ai_explanation': ai_response
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ======================================================
# API ROUTES - SCHEMES
# ======================================================

@app.route('/api/schemes/search', methods=['POST'])
def search_schemes():
    """Search for schemes"""
    try:
        data = request.json
        query = data.get('query', '')
        top_k = data.get('top_k', 5)
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        if scheme_embeddings is None or len(scheme_metadata) == 0:
            return jsonify({'error': 'Scheme database not loaded'}), 500
        
        # Search
        query_embed = embed_model.encode([query])
        similarities = cosine_similarity(query_embed, scheme_embeddings)[0]
        
        # Get more results initially to account for duplicates
        top_indices = np.argsort(similarities)[-(top_k * 3):][::-1]
        
        results = []
        seen_schemes = set()  # Track scheme names to avoid duplicates
        
        for idx in top_indices:
            meta = scheme_metadata[idx]
            sheet_name = meta['sheet']
            row_idx = meta['index']
            row = scheme_sheets[sheet_name].iloc[row_idx]
            
            scheme_name = row['Scheme Name']
            
            # Skip if we've already added this scheme
            if scheme_name in seen_schemes:
                continue
            
            seen_schemes.add(scheme_name)
            
            results.append({
                'scheme_name': scheme_name,
                'govt_level': row['Govt Level'],
                'scheme_type': row['Scheme Type'],
                'purpose': row['Purpose'],
                'benefits': row['Benefits'],
                'eligibility': row['Eligibility'],
                'how_to_apply': row['How to Apply'],
                'official_link': row['Official Link'],
                'status': row['Status'],
                'confidence': float(similarities[idx]),
                'district': row.get('District', 'N/A')
            })
            
            # Stop once we have enough unique results
            if len(results) >= top_k:
                break
        
        # Get AI recommendation
        context = "\n\n".join([f"{i+1}. {r['scheme_name']}: {r['benefits']}" for i, r in enumerate(results)])
        prompt = f"A farmer asked: '{query}'\n\nRelevant schemes:\n{context}\n\nProvide a brief, helpful recommendation in 2-3 sentences."
        
        try:
            ai_response = ollama.chat(
                model=OLLAMA_MODEL,
                messages=[{'role': 'user', 'content': prompt}],
                options={'temperature': 0.7}
            )['message']['content']
        except Exception as e:
            print(f"⚠️ Ollama AI Error: {e}")
            if results:
                top_scheme = results[0]
                ai_response = f"""Based on your query about "{query}", I recommend exploring the **{top_scheme['scheme_name']}** scheme. 

This {top_scheme['govt_level']} scheme offers: {top_scheme['benefits']}

**Eligibility:** {top_scheme['eligibility']}

**How to Apply:** {top_scheme['how_to_apply']}

The schemes listed below are ranked by relevance to your query. Review each one to find the best fit for your needs.

Note: AI-powered personalized recommendation is currently unavailable. Please ensure Ollama is running for enhanced AI insights."""
            else:
                ai_response = "No schemes found matching your criteria. Try different search terms."
        
        return jsonify({
            'results': results,
            'ai_recommendation': ai_response
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/schemes/district/<district>')
def get_district_schemes(district):
    """Get schemes for a specific district"""
    try:
        if 'District_Schemes' not in scheme_sheets:
            return jsonify({'error': 'District data not available'}), 500
        
        df = scheme_sheets['District_Schemes']
        district_data = df[df['District'].str.contains(district, case=False, na=False)]
        
        schemes = []
        for _, row in district_data.iterrows():
            schemes.append({
                'scheme_name': row['Scheme Name'],
                'scheme_type': row['Scheme Type'],
                'benefits': row['Benefits'],
                'eligibility': row['Eligibility'],
                'how_to_apply': row['How to Apply'],
                'contact': row['District Contact']
            })
        
        return jsonify({'schemes': schemes, 'count': len(schemes)})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/schemes/msp')
def get_msp_rates():
    """Get MSP rates"""
    try:
        if 'MSP_Details' not in scheme_sheets:
            return jsonify({'error': 'MSP data not available'}), 500
        
        df = scheme_sheets['MSP_Details']
        
        msp_data = []
        for _, row in df.iterrows():
            msp_data.append({
                'crop_name': row['Crop Name'],
                'season': row['Season'],
                'category': row['Category'],
                'unit': row['Unit'],
                'msp_value': row['MSP Value'],
                'remarks': row['Remarks']
            })
        
        return jsonify({'msp_rates': msp_data})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ======================================================
# API ROUTES - WEATHER
# ======================================================

@app.route('/api/weather/current', methods=['POST'])
def get_current_weather():
    """Get current weather"""
    try:
        data = request.json
        location = data.get('location', '')
        
        if not location:
            return jsonify({'error': 'Location is required'}), 400
        
        if WEATHER_API_KEY == "YOUR_API_KEY_HERE":
            return jsonify({'error': 'Weather API key not configured'}), 500
        
        # Get weather data
        url = f"http://api.openweathermap.org/data/2.5/weather?q={location},IN&appid={WEATHER_API_KEY}&units=metric"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return jsonify({'error': 'Location not found'}), 404
        
        weather_data = response.json()
        
        result = {
            'location': weather_data['name'],
            'temperature': weather_data['main']['temp'],
            'feels_like': weather_data['main']['feels_like'],
            'temp_min': weather_data['main']['temp_min'],
            'temp_max': weather_data['main']['temp_max'],
            'humidity': weather_data['main']['humidity'],
            'pressure': weather_data['main']['pressure'],
            'description': weather_data['weather'][0]['description'],
            'wind_speed': weather_data['wind']['speed'],
            'clouds': weather_data['clouds']['all']
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/weather/forecast', methods=['POST'])
def get_weather_forecast():
    """Get weather forecast"""
    try:
        data = request.json
        location = data.get('location', '')
        
        if not location:
            return jsonify({'error': 'Location is required'}), 400
        
        if WEATHER_API_KEY == "YOUR_API_KEY_HERE":
            return jsonify({'error': 'Weather API key not configured'}), 500
        
        url = f"http://api.openweathermap.org/data/2.5/forecast?q={location},IN&appid={WEATHER_API_KEY}&units=metric"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return jsonify({'error': 'Location not found'}), 404
        
        forecast_data = response.json()
        
        # Process forecast
        daily_forecast = {}
        for item in forecast_data['list'][:40]:
            dt = datetime.fromtimestamp(item['dt'])
            date_key = dt.strftime('%Y-%m-%d')
            
            if date_key not in daily_forecast:
                daily_forecast[date_key] = {
                    'date': date_key,
                    'temps': [],
                    'conditions': [],
                    'rain_prob': 0
                }
            
            daily_forecast[date_key]['temps'].append(item['main']['temp'])
            daily_forecast[date_key]['conditions'].append(item['weather'][0]['description'])
            daily_forecast[date_key]['rain_prob'] = max(daily_forecast[date_key]['rain_prob'], item.get('pop', 0) * 100)
        
        # Format daily summaries
        forecast = []
        for date_key in sorted(daily_forecast.keys())[:5]:
            day_data = daily_forecast[date_key]
            forecast.append({
                'date': date_key,
                'temp_min': min(day_data['temps']),
                'temp_max': max(day_data['temps']),
                'condition': max(set(day_data['conditions']), key=day_data['conditions'].count),
                'rain_probability': day_data['rain_prob']
            })
        
        return jsonify({'forecast': forecast})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/weather/advisory', methods=['POST'])
def get_farming_advisory():
    """Get AI farming advisory based on weather"""
    try:
        data = request.json
        location = data.get('location', '')
        weather_data = data.get('weather_data', {})
        
        if not location or not weather_data:
            return jsonify({'error': 'Location and weather data required'}), 400
        
        context = f"""Location: {location}
Temperature: {weather_data.get('temperature')}°C
Humidity: {weather_data.get('humidity')}%
Condition: {weather_data.get('description')}"""

        prompt = f"""You are an agricultural expert. Based on this weather:

{context}

Provide brief farming advice covering:
1. Suitable activities for today
2. Activities to avoid
3. Irrigation recommendations
4. Any weather-related risks

Keep it concise and practical."""

        try:
            ai_response = ollama.chat(
                model=OLLAMA_MODEL,
                messages=[{'role': 'user', 'content': prompt}],
                options={'temperature': 0.7}
            )['message']['content']
        except Exception as e:
            print(f"⚠️ Ollama AI Error: {e}")
            temp = weather_data.get('temperature', 0)
            humidity = weather_data.get('humidity', 0)
            condition = weather_data.get('description', '').lower()
            
            ai_response = f"""**Weather-Based Farming Advisory for {location}:**

**Current Conditions:** {weather_data.get('description', 'N/A').title()}, {temp}°C, {humidity}% humidity

**Recommended Activities:**
"""
            if 'rain' in condition:
                ai_response += "- Avoid irrigation as natural rainfall is occurring\n- Postpone pesticide/fertilizer application\n- Check drainage systems\n- Harvest mature crops if possible before heavy rain\n"
            elif temp > 35:
                ai_response += "- Irrigate crops early morning or late evening\n- Provide shade for sensitive crops\n- Monitor for heat stress\n- Increase watering frequency\n"
            elif temp < 15:
                ai_response += "- Protect sensitive crops from cold\n- Reduce irrigation frequency\n- Monitor for frost damage\n- Cover young plants if needed\n"
            else:
                ai_response += "- Good conditions for most farming activities\n- Regular irrigation as per crop needs\n- Suitable for pesticide/fertilizer application\n- Good time for planting\n"
            
            ai_response += f"\n**Irrigation:** {'Reduce watering' if humidity > 70 else 'Normal watering schedule'}\n"
            ai_response += "\nNote: AI-powered detailed advisory is currently unavailable. Please ensure Ollama is running for enhanced AI insights."
        
        return jsonify({'advisory': ai_response})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ======================================================
# API ROUTES - CROP PLANNING
# ======================================================

@app.route('/api/crop-planning/recommend', methods=['POST'])
def recommend_crop():
    """Recommend crop based on farmer's inputs"""
    try:
        data = request.json
        district = data.get('district', '')
        season = data.get('season', '')
        land_acres = data.get('land_acres', 0)
        water_resources = data.get('water_resources', '')
        
        if not district or not season:
            return jsonify({'error': 'District and season are required'}), 400
        
        if crop_planning_data is None:
            return jsonify({'error': 'Crop planning database not loaded'}), 500
        
        # Filter data based on inputs
        filtered_data = crop_planning_data[
            (crop_planning_data['district'].str.contains(district, case=False, na=False)) &
            (crop_planning_data['season'].str.contains(season, case=False, na=False))
        ]
        
        # Further filter by water resources if provided
        if water_resources:
            filtered_data = filtered_data[
                filtered_data['resources'].str.contains(water_resources, case=False, na=False)
            ]
        
        # Get top recommendations
        recommendations = []
        for _, row in filtered_data.head(10).iterrows():
            recommendations.append({
                'district': row['district'],
                'taluka': row['taluka'],
                'season': row['season'],
                'land_acres': row['land_acres'],
                'resources': row['resources'],
                'duration_days': row['duration_days'],
                'recommended_crop': row['recommended_crop'],
                'reason': row['reason']
            })
        
        # Get AI recommendation
        if recommendations:
            context = f"""Farmer Details:
District: {district}
Season: {season}
Land: {land_acres} acres
Water Resources: {water_resources}

Top Crop Recommendations:
"""
            for i, rec in enumerate(recommendations[:5], 1):
                context += f"\n{i}. {rec['recommended_crop']} - {rec['reason']} (Duration: {rec['duration_days']})"
            
            prompt = f"""{context}

Provide a brief, practical recommendation to the farmer in 3-4 sentences:
1. Which crop is best suited
2. Why it's appropriate for their conditions
3. Key considerations for success"""
            
            try:
                ai_response = ollama.chat(
                    model=OLLAMA_MODEL,
                    messages=[{'role': 'user', 'content': prompt}],
                    options={'temperature': 0.7}
                )['message']['content']
            except Exception as e:
                print(f"⚠️ Ollama AI Error: {e}")
                top_crops = recommendations[:3]
                crop_names = ", ".join([c['recommended_crop'] for c in top_crops])
                ai_response = f"""**Recommended Crops for {district} - {season} Season:**

Based on your location and season, the top recommended crops are: **{crop_names}**.

**Why These Crops:**
"""
                for i, crop in enumerate(top_crops, 1):
                    ai_response += f"\n{i}. **{crop['recommended_crop']}** - {crop['reason']} (Duration: {crop['duration_days']})"
                
                if water_resources:
                    ai_response += f"\n\n**Water Resources:** Your {water_resources} availability matches well with these crops."
                
                ai_response += "\n\n**Key Considerations:**\n- Follow recommended planting schedules\n- Ensure proper soil preparation\n- Monitor weather conditions regularly\n- Use quality seeds from certified sources\n\nNote: AI-powered personalized insights are currently unavailable. Please ensure Ollama is running for enhanced recommendations."
        else:
            ai_response = "No recommendations found for your criteria"
        
        return jsonify({
            'recommendations': recommendations,
            'ai_recommendation': ai_response,
            'count': len(recommendations)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/crop-planning/districts')
def get_districts():
    """Get list of districts"""
    try:
        if crop_planning_data is None:
            return jsonify({'error': 'Crop planning database not loaded'}), 500
        
        districts = sorted(crop_planning_data['district'].unique().tolist())
        return jsonify({'districts': districts})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ======================================================
# API ROUTES - GENERAL
# ======================================================

@app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    """General AI chat"""
    try:
        data = request.json
        message = data.get('message', '')
        context = data.get('context', 'general')
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        prompt = f"You are a helpful agricultural advisor for farmers in Maharashtra, India. Answer this question briefly and practically:\n\n{message}"
        
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{'role': 'user', 'content': prompt}]
        )['message']['content']
        
        return jsonify({'response': response})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/status')
def get_status():
    """Get system status"""
    status = {
        'disease_module': disease_data is not None,
        'scheme_module': len(scheme_sheets) > 0,
        'weather_module': WEATHER_API_KEY != "YOUR_API_KEY_HERE",
        'crop_planning_module': crop_planning_data is not None,
        'ai_model': OLLAMA_MODEL,
        'disease_records': len(disease_data) if disease_data is not None else 0,
        'scheme_records': len(scheme_metadata),
        'crop_planning_records': len(crop_planning_data) if crop_planning_data is not None else 0
    }
    return jsonify(status)

# ======================================================
# RUN APPLICATION
# ======================================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌾 KRISHISEVA AI - WEB APPLICATION")
    print("="*60)
    print("\n✅ Server starting...")
    print("📡 Access the application at: http://localhost:5000")
    print("\n💡 Press Ctrl+C to stop the server\n")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
