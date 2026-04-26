# preprocessing.py — IndianFood10 | EfficientNetB0 | IMG_SIZE=224
import io
import numpy as np
import tensorflow as tf
from PIL import Image

IMG_SIZE = 224

def preprocess_pil(pil_image):
    img = pil_image.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
    arr = np.array(img, dtype=np.float32)
    arr = tf.keras.applications.efficientnet.preprocess_input(arr)
    return np.expand_dims(arr, axis=0)

def preprocess_bytes(image_bytes):
    return preprocess_pil(Image.open(io.BytesIO(image_bytes)))

def preprocess_filepath(filepath):
    return preprocess_pil(Image.open(filepath))