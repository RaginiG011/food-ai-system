"""
app.py — NutriVision Flask Backend
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import os, sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from recommender          import recommend
from database             import init_db, insert_meal, get_today_meals
from fuzzy.fuzzy_pipeline import full_pipeline

init_db()

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def safe_float(val):
    try:
        return float(val) if val is not None else 0.0
    except (TypeError, ValueError):
        return 0.0


def normalise_nutrition(raw):
    return {
        "weight"  : safe_float(raw.get("weight",   0)),
        "calories": safe_float(raw.get("calories", 0)),
        "protein" : safe_float(raw.get("protein",  0)),
        "carbs"   : safe_float(raw.get("carbs")    or raw.get("carbohydrates", 0)),
        "fat"     : safe_float(raw.get("fat")      or raw.get("fats",          0)),
        "fiber"   : safe_float(raw.get("fiber",    0)),
    }


@app.route("/")
def home():
    return jsonify({"status": "NutriVision API running 🚀"})


@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        username  = request.form.get("username", "guest").strip()
        meal_type = request.form.get("meal",     "lunch")
        food_type = request.form.get("type",     "main")
        files     = request.files.getlist("file")

        if not files:
            return jsonify({"error": "No files uploaded"}), 400

        results = []

        for file in files:
            save_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(save_path)

            raw_result    = full_pipeline(save_path)
            print(f"[DEBUG] Pipeline: {raw_result}")

            clean_result  = {
                "food"      : str(raw_result.get("food",       "unknown")),
                "confidence": safe_float(raw_result.get("confidence", 0)),
                "portion"   : str(raw_result.get("portion",    "medium")),
                "nutrition" : normalise_nutrition(raw_result.get("nutrition", {}))
            }
            print(f"[DEBUG] Clean: {clean_result}")

            insert_meal(username, clean_result, meal_type, food_type, image_path=save_path)
            results.append(clean_result)

        history   = get_today_meals(username)
        print(f"[DEBUG] History ({len(history)} rows): {history}")

        total_cal = sum(r["nutrition"]["calories"] for r in results)

        combined  = {
            "calories": total_cal,
            "protein" : sum(r["nutrition"]["protein"] for r in results),
            "carbs"   : sum(r["nutrition"]["carbs"]   for r in results),
            "fat"     : sum(r["nutrition"]["fat"]      for r in results),
        }

        rec = recommend(combined, history)

        return jsonify({
            "results"        : results,
            "total_calories" : round(total_cal, 1),
            "history"        : history,
            "recommendation" : rec
        })

    except Exception as e:
        import traceback
        print(f"[ERROR] {e}")
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)