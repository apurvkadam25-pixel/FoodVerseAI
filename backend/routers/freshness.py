import os
import shutil
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PIL import Image, ImageStat

router = APIRouter(prefix="/api/freshness", tags=["Food Freshness"])


def preprocess_and_extract_features(image_path: str) -> dict:
    with Image.open(image_path) as img:
        original_size = img.size  # (width, height)
        original_format = img.format or "UNKNOWN"

        rgb_img = img.convert("RGB")
        resized_img = rgb_img.resize((512, 512))

        stat = ImageStat.Stat(resized_img)
        mean_r, mean_g, mean_b = [round(val, 2) for val in stat.mean]
        avg_brightness = round(sum(stat.mean) / 3, 2)
        color_variation = round(sum(stat.stddev) / 3, 2)

        return {
            "original_width": original_size[0],
            "original_height": original_size[1],
            "format": original_format,
            "processed_size": [512, 512],
            "mean_rgb": {"r": mean_r, "g": mean_g, "b": mean_b},
            "avg_brightness": avg_brightness,
            "color_variation": color_variation,
        }


@router.post("/preprocess")
async def preprocess_food_image(
    file: UploadFile = File(...),
    food_name: str = Form(default=""),
):
    os.makedirs("temp_uploads", exist_ok=True)
    temp_path = f"temp_uploads/{file.filename}"

    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        features = preprocess_and_extract_features(temp_path)
        return {
            "food_name": food_name or file.filename,
            "status": "preprocessed",
            "features": features,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)