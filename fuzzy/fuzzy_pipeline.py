# ===============================
# Imports
# ===============================
import sys
import os
import cv2
import json
import numpy as np
import pandas as pd
import tensorflow as tf
from PIL import Image
import skfuzzy as fuzz
from skfuzzy import control as ctrl
from keras.models import load_model

# ===============================
# Paths (IMPORTANT)
# ===============================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(BASE_DIR, "model", "best_model_indian10.h5")
CLASS_PATH = os.path.join(BASE_DIR, "model", "class_indices.json")
CSV_PATH = os.path.join(BASE_DIR, "data", "nutrition.csv")

# ===============================
# Load CSV
# ===============================
df = pd.read_csv(CSV_PATH)
df.columns = df.columns.str.strip().str.lower()
df['weight'] = df['weight'].astype(str).str.replace('g', '').astype(float)

def get_food_rows(food):
    return df[df['label'] == food.lower()].sort_values(by='weight')

def get_nutrition_from_csv(food, portion_index):
    food_data = get_food_rows(food)

    if len(food_data) == 0:
        return {"error": "Food not found"}

    if portion_index == 0:
        row = food_data.iloc[0]
    elif portion_index == 1:
        row = food_data.iloc[len(food_data)//2]
    else:
        row = food_data.iloc[-1]

    return {
        "weight": float(row["weight"]),
        "calories": int(row["calories"]),
        "protein": float(row["protein"]),
        "carbohydrates": float(row["carbohydrates"]),
        "fats": float(row["fats"])
    }

# ===============================
# Fuzzy Logic Setup
# ===============================
portion_input = ctrl.Antecedent(np.arange(0, 3, 0.1), 'portion_input')
portion_output = ctrl.Consequent(np.arange(0, 3, 0.1), 'portion_output')

portion_input['small'] = fuzz.trimf(portion_input.universe, [0, 0, 1])
portion_input['medium'] = fuzz.trimf(portion_input.universe, [0, 1, 2])
portion_input['large'] = fuzz.trimf(portion_input.universe, [1, 2, 2])

portion_output['small'] = fuzz.trimf(portion_output.universe, [0, 0, 1])
portion_output['medium'] = fuzz.trimf(portion_output.universe, [0, 1, 2])
portion_output['large'] = fuzz.trimf(portion_output.universe, [1, 2, 2])

rules = [
    ctrl.Rule(portion_input['small'], portion_output['small']),
    ctrl.Rule(portion_input['medium'], portion_output['medium']),
    ctrl.Rule(portion_input['large'], portion_output['large'])
]

system = ctrl.ControlSystem(rules)
simulator = ctrl.ControlSystemSimulation(system)

def get_fuzzy_portion(signal):
    simulator.input['portion_input'] = signal
    simulator.compute()
    value = simulator.output['portion_output']

    if value < 0.75:
        return 0
    elif value < 1.5:
        return 1
    else:
        return 2

def nutrition_pipeline(food, portion_signal):
    portion_index = get_fuzzy_portion(portion_signal)
    nutrition = get_nutrition_from_csv(food, portion_index)

    return {
        "food": food,
        "portion": ["small", "medium", "large"][portion_index],
        "nutrition": nutrition
    }

# ===============================
# Load Model
# ===============================
model = load_model(MODEL_PATH)

with open(CLASS_PATH) as f:
    class_indices = json.load(f)

class_names = {int(k): v for k, v in class_indices.items()}

# ===============================
# Image Processing
# ===============================
def preprocess(img_path):
    img = Image.open(img_path).convert("RGB").resize((224, 224))
    arr = np.array(img, dtype=np.float32)

    arr = tf.keras.applications.efficientnet.preprocess_input(arr)

    return np.expand_dims(arr, axis=0)

def predict_food(img_path):
    img = preprocess(img_path)

    preds = model.predict(img, verbose=0)[0]
    idx = int(np.argmax(preds))

    food = class_names[idx]
    confidence = float(preds[idx])

    return food, confidence

# ===============================
# Portion Estimation
# ===============================
def estimate_portion_signal(img_path):
    img = cv2.imread(img_path)

    if img is None:
        return 1.0  # fallback

    h, w, _ = img.shape
    area = h * w

    if area < 100000:
        return 0.5
    elif area < 300000:
        return 1.2
    else:
        return 1.8

# ===============================
# FULL PIPELINE (MAIN FUNCTION)
# ===============================
def full_pipeline(img_path):
    food, confidence = predict_food(img_path)

    portion_signal = estimate_portion_signal(img_path)

    result = nutrition_pipeline(food, portion_signal)

    return {
        "food": food,
        "confidence": confidence,
        "portion": result["portion"],
        "nutrition": result["nutrition"]
    }

# ===============================
# TEST (optional)
# ===============================
if __name__ == "__main__":
    test_image = os.path.join(BASE_DIR, "test.jpg")  # put a test image
    print(full_pipeline(test_image))