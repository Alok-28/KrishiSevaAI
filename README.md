<div align="center">

# 🌾 KrishiSeva AI

### Smart Farming Assistant for Maharashtra Farmers

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Llama3](https://img.shields.io/badge/AI-Llama3-FF6B35?style=for-the-badge&logo=meta&logoColor=white)](https://ollama.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

*Empowering farmers with AI-powered disease diagnosis, government scheme discovery, real-time weather advisory, and smart crop planning.*

[Features](#-features) • [Demo](#-demo) • [Quick Start](#-quick-start) • [Tech Stack](#-tech-stack) • [API](#-api-endpoints)

</div>

---

## 📖 About

**KrishiSeva AI** is a full-stack web application built to help farmers in Maharashtra, India make smarter agricultural decisions. It combines the power of **Llama3 AI**, **semantic search**, and **real-time weather data** to provide actionable insights — all through a clean, responsive web interface.

Whether a farmer wants to identify a crop disease, find the right government subsidy, check weather before irrigation, or plan which crop to grow this season — KrishiSeva AI has it covered.

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🏥 Disease Diagnosis
- Describe symptoms → get instant diagnosis
- Matches against a comprehensive disease database
- AI-generated treatment & prevention advice
- Confidence score for each match

</td>
<td width="50%">

### 💰 Government Schemes
- Semantic search across 500+ schemes
- Central & Maharashtra State schemes
- District-wise scheme filtering
- MSP (Minimum Support Price) rates

</td>
</tr>
<tr>
<td width="50%">

### 🌤️ Weather Advisory
- Real-time weather for any Maharashtra city
- 5-day forecast with rain probability
- AI-generated farming advisory based on conditions
- Irrigation and activity recommendations

</td>
<td width="50%">

### 🚜 Crop Planning
- Smart crop recommendations by district & season
- Filter by water availability (High/Medium/Low)
- Land size consideration
- AI insights on best crop choices

</td>
</tr>
</table>

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- [Ollama](https://ollama.com) installed and running
- OpenWeatherMap API key ([get free key](https://openweathermap.org/api))
- Excel datasets (Disease, Schemes, Crop Planning)

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/krishiseva-ai.git
cd krishiseva-ai
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Ollama + Llama3

```bash
# Install Ollama from https://ollama.com
ollama serve
ollama pull llama3
```

### 4. Configure the App

Edit `config.py` with your file paths:

```python
DISEASE_DATABASE_PATH = r"C:\path\to\Disease Dataset.xlsx"
SCHEME_DATABASE_PATH  = r"C:\path\to\Maharashtra_Schemes.xlsx"
CROP_PLANNING_PATH    = r"C:\path\to\update_crop.xlsx"
```

Set your Weather API key — in `config.py`:
```python
WEATHER_API_KEY = "your_openweathermap_api_key_here"
```
Or as an environment variable:
```bash
# Windows
set WEATHER_API_KEY=your_key_here

# Linux / Mac
export WEATHER_API_KEY=your_key_here
```

### 5. Run the App

```bash
python app.py
```

Open **http://localhost:5000** in your browser. �

---

## 🗂️ Project Structure

```
krishiseva-ai/
│
├── app.py                  # Flask backend & all API endpoints
├── config.py               # Configuration (paths, keys, settings)
├── requirements.txt        # Python dependencies
├── .gitignore              # Git ignore rules
├── README.md               # This file
│
├── templates/              # HTML pages (Jinja2)
│   ├── index.html          # Home page
│   ├── disease.html        # Disease diagnosis
│   ├── schemes.html        # Government schemes
│   ├── weather.html        # Weather advisory
│   └── crop_planning.html  # Crop planning
│
└── static/
    ├── css/style.css       # Main stylesheet
    ├── js/main.js          # JavaScript
    └── images/             # Screenshots / assets
```

---

## 🔧 Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | Python, Flask | Web server & REST API |
| **AI Model** | Ollama + Llama3 | Natural language responses |
| **Semantic Search** | Sentence Transformers (`all-MiniLM-L6-v2`) | Embedding-based matching |
| **Similarity** | Scikit-learn (cosine similarity) | Finding best matches |
| **Data** | Pandas, NumPy | Excel data processing |
| **Weather** | OpenWeatherMap API | Real-time weather data |
| **Frontend** | HTML5, CSS3, JavaScript | Responsive UI |
| **Icons** | Font Awesome 6 | UI icons |
| **Storage** | Browser Session Storage | Result persistence |

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/disease/diagnose` | Diagnose crop disease from symptoms |
| `POST` | `/api/schemes/search` | Semantic search for schemes |
| `GET`  | `/api/schemes/district/<name>` | Get schemes by district |
| `GET`  | `/api/schemes/msp` | Get MSP rates |
| `POST` | `/api/weather/current` | Get current weather |
| `POST` | `/api/weather/forecast` | Get 5-day forecast |
| `POST` | `/api/weather/advisory` | Get AI farming advisory |
| `POST` | `/api/crop-planning/recommend` | Get crop recommendations |
| `GET`  | `/api/status` | Check system status |

### Example Request

```bash
curl -X POST http://localhost:5000/api/disease/diagnose \
  -H "Content-Type: application/json" \
  -d '{
    "crop": "Tomato",
    "plant_part": "Leaf",
    "symptoms": "Yellow spots with brown borders"
  }'
```

---

## ⚙️ Configuration Reference

| Setting | Description | Default |
|---------|-------------|---------|
| `DISEASE_DATABASE_PATH` | Path to disease Excel file | — |
| `SCHEME_DATABASE_PATH` | Path to schemes Excel file | — |
| `CROP_PLANNING_PATH` | Path to crop planning Excel file | — |
| `WEATHER_API_KEY` | OpenWeatherMap API key | — |
| `OLLAMA_MODEL` | AI model name | `llama3` |
| `EMBEDDING_MODEL` | Sentence transformer model | `all-MiniLM-L6-v2` |
| `TOP_K_RESULTS` | Number of search results | `5` |

---

## � Requirements

```
flask
flask-cors
pandas
numpy
ollama
sentence-transformers
scikit-learn
requests
openpyxl
```

Install all at once:
```bash
pip install -r requirements.txt
```

---

## 💡 How It Works

```
User Input
    │
    ▼
Flask API Endpoint
    │
    ├──► Pandas filters Excel database
    │
    ├──► Sentence Transformers creates embeddings
    │         │
    │         └──► Cosine Similarity finds best match
    │
    └──► Llama3 (via Ollama) generates explanation
              │
              ▼
         JSON Response → Browser displays result
                              │
                              └──► Session Storage saves for persistence
```

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [Ollama](https://ollama.com) — Local LLM runtime
- [Meta Llama3](https://llama.meta.com) — Open source AI model
- [Sentence Transformers](https://www.sbert.net) — Semantic search
- [OpenWeatherMap](https://openweathermap.org) — Weather data
- [Font Awesome](https://fontawesome.com) — Icons

---

<div align="center">

**🌾 Jai Jawan, Jai Kisan! 🌾**

*Built with ❤️ for the farmers of Maharashtra*

</div>
