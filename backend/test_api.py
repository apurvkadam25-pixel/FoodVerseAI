from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_and_app():
    assert client.get("/").status_code == 200
    assert client.get("/app").status_code == 200


def test_food_recognition_normal_and_empty():
    # Normal input
    res_ok = client.post("/api/food-recognition/analyze", data={"text_context": "apple"})
    assert res_ok.status_code == 200
    body = res_ok.json()
    assert "health_score" in body

    # Edge case: empty input should return a clean 400 error, not a server crash
    res_empty = client.post("/api/food-recognition/analyze", data={"text_context": ""})
    assert res_empty.status_code == 400


def test_hygiene_edge_cases():
    # Edge case: high fridge temperature and missing hygiene checks
    res = client.post(
        "/api/hygiene/check",
        json={
            "kitchen_name": "Test Kitchen",
            "fridge_temp_c": 12.0,
            "surface_sanitized": False,
            "staff_handwashing": False,
            "raw_cooked_separated": False,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["hygiene_score"] == 0
    assert data["hygiene_status"] == "Critical / Action Required"


def test_meal_planner_edge_cases():
    # Edge case: very low calorie target should still stay safe (>= 1200)
    res = client.post(
        "/api/meal-planner/generate",
        json={
            "name": "Edge Tester",
            "goal": "weight_loss",
            "diet_type": "vegan",
            "allergies": ["nuts"],
            "daily_calorie_target": 500,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["profile"]["target_calories"] >= 1200