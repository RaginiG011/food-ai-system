# 🍽️ NutriVision — AI Food Calorie Estimation System

An intelligent food recognition and nutrition analysis system built using
Deep Learning (CNN), Fuzzy Logic, and Flask.

## 🚀 Features
- Food Recognition — CNN trained on 30+ Indian food categories
- Portion Estimation — Fuzzy logic engine automatically estimates portion size
- Nutrition Breakdown — Calories, protein, carbs, fat, fiber per meal
- Meal Tracking — Tracks breakfast, lunch, dinner across the day
- Smart Recommendations — Personalized dietary advice based on daily intake
- Interactive Dashboard — Charts and visual nutrition breakdown

## 🛠️ Tech Stack
| Component | Technology |
|---|---|
| Food Classification | TensorFlow / Keras CNN |
| Portion Estimation | Scikit-Fuzzy |
| Backend API | Flask + Flask-CORS |
| Frontend | HTML, CSS, JavaScript, Chart.js |
| Database | SQLite |

## 📁 Project Structure
food-ai-system/
├── app/
│   ├── app.py
│   ├── database.py
│   └── recommender.py
├── data/
│   └── nutrition.csv
├── frontend/
│   ├── index.html
│   └── analyze.html
├── fuzzy/
│   └── fuzzy_pipeline.py
├── model/
│   ├── predict.py
│   ├── preprocessing.py
│   └── class_indices.json
├── requirements.txt
└── README.md

## ⚙️ Setup
pip install -r requirements.txt
cd app
python app.py

## 📊 Model
- Classes: 30 Indian food categories
- Training images: 50 per class
- Model: Custom CNN (best_model_indian10)
- Note: Model .h5 file not included due to size. Train using provided scripts.