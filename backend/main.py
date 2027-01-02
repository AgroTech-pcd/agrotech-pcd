import io, json, uuid
from datetime import datetime, timezone

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from PIL import Image, ImageOps

MIN_CONFIDENCE = 0.70  # placeholder: set after testing real photos
MAX_BYTES = 5 * 1024 * 1024
MODEL_VERSION = "efficientnetb0-16class-v1"

# model class name -> (crop, condition code, display name)
CLASSES = {
    "bellpepper_Bacterial Spot": ("pepper", "bacterial_leaf_spot", "Bacterial leaf spot"),
    "bellpepper_Cercospora Leaf Spot": ("pepper", "cercospora_leaf_spot", "Cercospora leaf spot"),
    "bellpepper_Healthy": ("pepper", "healthy", "Healthy"),
    "bellpepper_Leaf Curl": ("pepper", "leaf_curl", "Leaf curl"),
    "bellpepper_Nutrition Deficiency": ("pepper", "nutrition_deficiency", "Nutrition deficiency"),
    "bellpepper_Powdery Mildew": ("pepper", "powdery_mildew", "Powdery mildew"),
    "chili_Anthracnose": ("pepper", "anthracnose", "Anthracnose"),
    "chili_Cercospora Leaf Spot": ("pepper", "cercospora_leaf_spot", "Cercospora leaf spot"),
    "chili_Fresh Leaf": ("pepper", "healthy", "Healthy"),
    "chili_Leaf Curl Disease": ("pepper", "leaf_curl", "Leaf curl"),
    "onion_alternaria_d": ("onion", "alternaria", "Alternaria"),
    "onion_bulb_blight_d": ("onion", "bulb_blight", "Bulb blight"),
    "onion_caterpillars_p": ("onion", "caterpillars", "Caterpillars"),
    "onion_fusarium_d": ("onion", "fusarium", "Fusarium"),
    "onion_healthy_leaf": ("onion", "healthy", "Healthy"),
    "onion_virosis_d": ("onion", "virosis", "Virosis"),
}

app = FastAPI()
model = tf.keras.models.load_model("agrotech_model.keras")
names = json.load(open("classes.json"))


def error(status, code, message):
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


@app.exception_handler(RequestValidationError)
def bad_request(request, exc):
    return error(400, "invalid_request", "Send 'image' and 'consent'.")


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/api/v1/predict")
def predict(image: UploadFile = File(...), consent: bool = Form(...)):
    data = image.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        return error(413, "image_too_large", "Image must be 5 MB or less.")
    try:
        img = Image.open(io.BytesIO(data))
        if img.format not in ("JPEG", "PNG"):
            raise ValueError
        img = ImageOps.exif_transpose(img).convert("RGB")
    except Exception:
        return error(415, "unsupported_image_type", "Use a JPEG or PNG photo.")

    img = img.resize((224, 224), Image.BILINEAR)
    out = model.predict(np.array(img, dtype="float32")[None], verbose=0)[0]

    # Bell and chili classes for the same pepper condition are added together
    totals = {}
    for name, p in zip(names, out):
        key = CLASSES[name]
        totals[key] = totals.get(key, 0.0) + float(p)
    (crop, code, label), score = max(totals.items(), key=lambda kv: kv[1])

    sure = score >= MIN_CONFIDENCE
    # The photo is not saved yet, whatever the consent value
    return {
        "prediction_id": str(uuid.uuid4()),
        "crop": crop,
        "status": "diagnosed" if sure else "low_confidence",
        "condition": code if sure else None,
        "condition_name": label if sure else None,
        "confidence": round(score, 4),
        "advice": [],  # add only approved advice
        "next_step": "show_advice" if sure else "retake_or_refer",
        "model_version": MODEL_VERSION,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
