# predict.py — IndianFood10 | EfficientNetB0
import os, json
import numpy as np
import tensorflow as tf
from preprocessing import preprocess_bytes, preprocess_filepath

_DIR   = os.path.dirname(os.path.abspath(__file__))
_MODEL = None
_INDEX = None
THRESH = 0.25

def _load():
    global _MODEL, _INDEX
    if _MODEL is None:
        keras_p = os.path.join(_DIR, "best_model_indian10.keras")
        h5_p    = os.path.join(_DIR, "best_model_indian10.h5")
        _MODEL  = tf.keras.models.load_model(
            keras_p if os.path.exists(keras_p) else h5_p
        )
    if _INDEX is None:
        with open(os.path.join(_DIR, "class_indices.json")) as f:
            _INDEX = json.load(f)

def predict_from_bytes(image_bytes):
    _load()
    preds = _MODEL.predict(preprocess_bytes(image_bytes), verbose=0)[0]
    idx   = int(np.argmax(preds))
    conf  = float(preds[idx])
    if conf < THRESH:
        return {"food": "unknown", "confidence": round(conf, 4)}
    top5 = sorted(
        [{"food": _INDEX[str(i)], "confidence": round(float(preds[i]), 4)}
         for i in range(len(preds))],
        key=lambda x: x["confidence"], reverse=True
    )[:5]
    return {"food": _INDEX[str(idx)], "confidence": round(conf, 4), "top5": top5}

def predict_from_file(path):
    with open(path, "rb") as f:
        return predict_from_bytes(f.read())

if __name__ == "__main__":
    import sys
    print(predict_from_file(sys.argv[1]))