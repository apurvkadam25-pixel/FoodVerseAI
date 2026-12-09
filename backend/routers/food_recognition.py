import base64
import io
import json
import os
import re
import shutil
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from groq import Groq
from PIL import Image
from pydantic import BaseModel

load_dotenv()

router = APIRouter(prefix="/api/food-recognition", tags=["Food Recognition"])

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL_NAME = "qwen/qwen3.8-27b"


class NutritionInfo(BaseModel):
    calories: int = 0
    protein: float = 0.0
    carbs: float = 0.0
    fat: float = 0.0
    fiber: float = 0.0
    sugar: float = 0.0


class FoodAnalysisResponse(BaseModel):
    food_name: str
    category: str = "General"
    confidence: float = 0.85
    ingredients: List[str] = []
    nutrition: NutritionInfo = NutritionInfo()
    notes: str = ""
    health_score: int = 0
    health_rating: str = "Moderate" 
    health_summary: str = ""        


def preprocess_image(img_path: str) -> str:
    with Image.open(img_path) as img:
        img = img.convert("RGB")
        img.thumbnail((1024, 1024))
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=85)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")


def analyze_with_groq(img_path: Optional[str], context: str) -> dict:
    content = []
    prompt_text = (
        "Identify the food in the image and/or context. "
        "Return ONLY valid JSON with keys: food_name, category, confidence, "
        "ingredients (list of strings), nutrition (calories, protein, carbs, fat, fiber, sugar), notes."
    )
    if context:
        prompt_text += f"\nContext: {context}"

    content.append({"type": "text", "text": prompt_text})

    if img_path:
        b64_img = preprocess_image(img_path)
        content.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"},
            }
        )

    completion = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": content}],
        temperature=0.2,
    )

    raw_text = completion.choices[0].message.content or "{}"
    cleaned = re.sub(r"```json|```", "", raw_text).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "food_name": "Detected Food",
            "category": "General",
            "confidence": 0.5,
            "ingredients": [],
            "nutrition": NutritionInfo().model_dump(),
            "notes": raw_text,
        }


def calculate_health_score(nutrition: dict) -> dict:
    calories = float(nutrition.get("calories") or 0)
    protein = float(nutrition.get("protein") or 0)
    fat = float(nutrition.get("fat") or 0)
    fiber = float(nutrition.get("fiber") or 0)
    sugar = float(nutrition.get("sugar") or 0)

    score = 70.0
    score += min(fiber * 2.5, 15.0)
    score += min(protein * 0.8, 15.0)
    score -= min(sugar * 0.7, 20.0)
    score -= min(fat * 0.6, 15.0)
    if calories > 600:
        score -= min((calories - 600) * 0.03, 15.0)

    final_score = max(0, min(100, round(score)))

    if final_score >= 75:
        rating = "Healthy"
        summary = "Good balance of nutrients and fiber."
    elif final_score >= 50:
        rating = "Moderate"
        summary = "Okay in moderation; watch sugar, fat, or portion size."
    else:
        rating = "Indulgent"
        summary = "High in sugar, fat, or calories; eat occasionally."

    return {
        "health_score": final_score,
        "health_rating": rating,
        "health_summary": summary,
    }

@router.post("/analyze", response_model=FoodAnalysisResponse)
async def analyze(
    file: Optional[UploadFile] = File(None),
    text_context: Optional[str] = Form(None),
):
    temp_files = []
    try:
        os.makedirs("temp_uploads", exist_ok=True)
        img_path = None
        if file:
            img_path = f"temp_uploads/{file.filename}"
            with open(img_path, "wb") as b:
                shutil.copyfileobj(file.file, b)
            temp_files.append(img_path)

        full_context = (text_context or "").strip()
        if not img_path and not full_context:
            raise HTTPException(status_code=400, detail="No input provided")

        data = analyze_with_groq(img_path, full_context)
        nutrition_data = data.get("nutrition") or {}
        health_info = calculate_health_score(nutrition_data)
        data["health_score"] = health_info["health_score"]
        data["health_rating"] = health_info["health_rating"]
        data["health_summary"] = health_info["health_summary"]
        return FoodAnalysisResponse(**data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        for path in temp_files:
            if os.path.exists(path):
                os.remove(path)