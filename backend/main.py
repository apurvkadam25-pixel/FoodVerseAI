from fastapi import FastAPI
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
def root():
    return {"message": "Food Verse AI backend is running"}