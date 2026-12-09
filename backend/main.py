from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from routers.food_recognition import router as food_recognition_router
from routers.freshness import router as freshness_router
from routers.hygiene import router as hygiene_router
from routers.meal_planner import router as meal_planner_router

app = FastAPI(title="Food Verse AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(food_recognition_router)
app.include_router(freshness_router)
app.include_router(hygiene_router)
app.include_router(meal_planner_router)


@app.get("/")
@app.get("/app", response_class=HTMLResponse)
def frontend_app():
    return """
    <!DOCTYPE html>
    <html>
    <head>
      <title>Food Verse AI</title>
      <style>
        body { font-family: Arial, sans-serif; max-width: 820px; margin: 30px auto; padding: 0 16px; }
        section { border: 1px solid #ddd; border-radius: 8px; padding: 16px; margin-bottom: 18px; }
        button { padding: 8px 14px; cursor: pointer; margin-top: 8px; }
        input, select { padding: 6px; margin: 4px 0; }
        pre { background: #f5f5f5; padding: 12px; border-radius: 6px; overflow-x: auto; }
      </style>
    </head>
    <body>
      <h1>Food Verse AI Dashboard</h1>
      <p>Connected to FastAPI backend modules.</p>

      <section>
        <h3>1. Food Recognition & Health Score</h3>
        <input id="foodText" type="text" placeholder="e.g. apple or biryani" />
        <button onclick="runFood()">Analyze Food</button>
        <pre id="foodOut">Waiting...</pre>
      </section>

      <section>
        <h3>2. Meal Planner</h3>
        <input id="goalInput" type="text" value="weight_loss" />
        <input id="dietInput" type="text" value="vegetarian" />
        <button onclick="runMeal()">Generate Meal Plan</button>
        <pre id="mealOut">Waiting...</pre>
      </section>

      <script>
        async function runFood() {
          const formData = new FormData();
          formData.append("text_context", document.getElementById("foodText").value || "apple");
          const res = await fetch("/api/food-recognition/analyze", { method: "POST", body: formData });
          document.getElementById("foodOut").textContent = JSON.stringify(await res.json(), null, 2);
        }

        async function runMeal() {
          const res = await fetch("/api/meal-planner/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              name: "Student",
              goal: document.getElementById("goalInput").value,
              diet_type: document.getElementById("dietInput").value,
              daily_calorie_target: 2000
            })
          });
          document.getElementById("mealOut").textContent = JSON.stringify(await res.json(), null, 2);
        }
      </script>
    </body>
    </html>
    """
def root():
    return {"message": "Food Verse AI backend is running"}