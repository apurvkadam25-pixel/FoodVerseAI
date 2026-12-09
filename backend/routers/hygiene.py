from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/hygiene", tags=["Restaurant Hygiene & Smart Kitchen"])


class KitchenCheckRequest(BaseModel):
    kitchen_name: str = "Main Kitchen"
    fridge_temp_c: float = 4.0
    surface_sanitized: bool = True
    staff_handwashing: bool = True
    raw_cooked_separated: bool = True


@router.post("/check")
def evaluate_kitchen_hygiene(payload: KitchenCheckRequest):
    score = 100
    issues = []
    actions = []

    if payload.fridge_temp_c > 5.0:
        score -= 30
        issues.append(f"Fridge temperature is {payload.fridge_temp_c}°C (above safe 5°C limit).")
        actions.append("Lower refrigerator temperature to 0°C–4°C immediately and check perishable items.")

    if not payload.surface_sanitized:
        score -= 25
        issues.append("Prep surfaces have not been sanitized.")
        actions.append("Clean and sanitize all food-prep counters and cutting boards.")

    if not payload.staff_handwashing:
        score -= 25
        issues.append("Handwashing protocol not confirmed.")
        actions.append("Ensure staff wash and sanitize hands before handling food.")

    if not payload.raw_cooked_separated:
        score -= 20
        issues.append("Raw and cooked foods are not separated.")
        actions.append("Store raw meats and cooked/ready-to-eat foods in separate containers/shelves.")

    score = max(0, score)

    if score >= 85:
        status = "Compliant / Safe"
    elif score >= 60:
        status = "Needs Attention"
    else:
        status = "Critical / Action Required"

    if not actions:
        actions.append("Maintain current hygiene and smart kitchen monitoring routine.")

    return {
        "kitchen_name": payload.kitchen_name,
        "hygiene_score": score,
        "hygiene_status": status,
        "issues_found": issues,
        "recommended_actions": actions,
    }