from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.preprocessing import OneHotEncoder, StandardScaler, MultiLabelBinarizer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import uvicorn
import json

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 1. Synthetic Dataset Creation (The "Database") ---
# In a real scenario, this would be loaded from a CSV/DB
foods_data = [
    {"id": 1, "name": "Milk", "type": "Dairy", "nature": "Cold", "heavy": 1, "gi": 27, "calories": 42},
    {"id": 2, "name": "Fish", "type": "Meat", "nature": "Hot", "heavy": 1, "gi": 0, "calories": 206},
    {"id": 3, "name": "Rice", "type": "Grain", "nature": "Neutral", "heavy": 0, "gi": 73, "calories": 130},
    {"id": 4, "name": "Curd (Yogurt)", "type": "Dairy", "nature": "Cold", "heavy": 1, "gi": 36, "calories": 59},
    {"id": 5, "name": "Lemon", "type": "Fruit", "nature": "Cold", "heavy": 0, "gi": 20, "calories": 29},
    {"id": 6, "name": "Chicken", "type": "Meat", "nature": "Hot", "heavy": 1, "gi": 0, "calories": 239},
    {"id": 7, "name": "Honey", "type": "Sweetener", "nature": "Hot", "heavy": 1, "gi": 58, "calories": 304},
    {"id": 8, "name": "Ghee", "type": "Fat", "nature": "Cold", "heavy": 1, "gi": 0, "calories": 900},
    {"id": 9, "name": "Banana", "type": "Fruit", "nature": "Cold", "heavy": 1, "gi": 51, "calories": 89},
    {"id": 10, "name": "Mango", "type": "Fruit", "nature": "Hot", "heavy": 1, "gi": 51, "calories": 60},
    {"id": 11, "name": "Cucumber", "type": "Vegetable", "nature": "Cold", "heavy": 0, "gi": 15, "calories": 16},
    {"id": 12, "name": "Pepper", "type": "Spice", "nature": "Hot", "heavy": 0, "gi": 0, "calories": 40},
    {"id": 13, "name": "Watermelon", "type": "Fruit", "nature": "Cold", "heavy": 0, "gi": 76, "calories": 30},
    {"id": 14, "name": "Turmeric", "type": "Spice", "nature": "Hot", "heavy": 0, "gi": 0, "calories": 300},
    {"id": 15, "name": "Tomato", "type": "Vegetable", "nature": "Cold", "heavy": 0, "gi": 38, "calories": 18},
    {"id": 16, "name": "Egg", "type": "Meat", "nature": "Hot", "heavy": 1, "gi": 0, "calories": 155},
    {"id": 17, "name": "Spinach", "type": "Vegetable", "nature": "Cold", "heavy": 0, "gi": 15, "calories": 23},
    {"id": 18, "name": "Almonds", "type": "Nut", "nature": "Hot", "heavy": 1, "gi": 0, "calories": 579},
    {"id": 19, "name": "Bread", "type": "Grain", "nature": "Neutral", "heavy": 1, "gi": 75, "calories": 265},
    {"id": 20, "name": "Cheese", "type": "Dairy", "nature": "Hot", "heavy": 1, "gi": 0, "calories": 402},
]

df_foods = pd.DataFrame(foods_data)

# Known Combinations Data (Training Set for Compatibility)
# Feature: [Nature1, Heavy1, GI1, Nature2, Heavy2, GI2] -> Target: Score (0-10)
# We will train a regressor on this.
training_combos = [
    ("Milk", "Fish", 0), ("Honey", "Ghee", 0), ("Banana", "Milk", 3),
    ("Curd (Yogurt)", "Fish", 1), ("Lemon", "Milk", 1), ("Watermelon", "Milk", 2),
    ("Rice", "Curd (Yogurt)", 9), ("Rice", "Chicken", 8), ("Tomato", "Cucumber", 7),
    ("Bread", "Cheese", 6), ("Chicken", "Pepper", 10), ("Turmeric", "Milk", 10),
    ("Mango", "Milk", 5), ("Spinach", "Cheese", 8), ("Almonds", "Milk", 9),
    ("Egg", "Bread", 8), ("Fish", "Lemon", 9)
]

# --- 2. Train Compatibility Model (Regressor) ---
def prepare_model():
    X = []
    y = []
    
    for f1_name, f2_name, score in training_combos:
        row1 = df_foods[df_foods['name'] == f1_name].iloc[0]
        row2 = df_foods[df_foods['name'] == f2_name].iloc[0]
        
        # Features: Nature(Hot/Cold encoded), Heavy, GI for both
        # Simple heuristic encoding: Hot=1, Cold=-1, Neutral=0
        def encode_nature(n): return 1 if n=="Hot" else (-1 if n=="Cold" else 0)
        
        feat = [
            encode_nature(row1['nature']), row1['heavy'], row1['gi'],
            encode_nature(row2['nature']), row2['heavy'], row2['gi']
        ]
        X.append(feat)
        y.append(score)
        
    # Simple Regressor
    model = GradientBoostingRegressor(n_estimators=100)
    model.fit(X, y)
    return model

comp_model = prepare_model()

# --- 3. Request Models ---

class CompatibilityRequest(BaseModel):
    food1_id: int
    food2_id: int
    age: Optional[int] = None
    time: str # "day", "night"
    season: str # "summer", "winter", "rainy"
    
class SuggestionRequest(BaseModel):
    age: int
    disease: str
    season: str
    time: str

# --- 4. Logic & Endpoints ---

@app.get("/foods")
def get_foods():
    return [
        {"value": int(row['id']), "label": row['name']} 
        for _, row in df_foods.iterrows()
    ]

@app.post("/predict_compatibility")
def predict_comp(req: CompatibilityRequest):
    f1 = df_foods[df_foods['id'] == req.food1_id].iloc[0]
    f2 = df_foods[df_foods['id'] == req.food2_id].iloc[0]
    
    # Encode inputs for model
    def encode_nature(n): return 1 if n=="Hot" else (-1 if n=="Cold" else 0)
    
    features = [[
        encode_nature(f1['nature']), f1['heavy'], f1['gi'],
        encode_nature(f2['nature']), f2['heavy'], f2['gi']
    ]]
    
    # Base ML Prediction
    predicted_score = comp_model.predict(features)[0]
    
    # --- Apply Post-ML Adjustments (Heuristics/Rules) ---
    # The ML gives a general "chemistry" score, but we need specific Context adjustments
    reasons_pros = []
    reasons_cons = []
    
    # 1. Viruddha Ahara Checks (Safety Override)
    # Even if ML says ok, hard rules apply
    if (f1['name'] == 'Milk' and f2['name'] == 'Fish') or (f2['name'] == 'Milk' and f1['name'] == 'Fish'):
        predicted_score = 0
        reasons_cons.append("Milk and Fish is a classic Viruddha Ahara (incompatible) combination.")
        
    if (f1['name'] == 'Honey' and f2['name'] == 'Ghee') or (f2['name'] == 'Honey' and f1['name'] == 'Ghee'):
         predicted_score = 0
         reasons_cons.append("Equal parts Honey and Ghee are considered toxic.")

    # 2. Time/Season Context
    if req.time == 'night':
        if 'Curd' in f1['name'] or 'Curd' in f2['name']:
            predicted_score -= 2
            reasons_cons.append("Curd at night increases mucus.")
            
    if req.season == 'summer':
        if f1['nature'] == 'Hot' and f2['nature'] == 'Hot':
            predicted_score -= 1
            reasons_cons.append("Too much heat in Summer.")
        if f1['nature'] == 'Cold' and f2['nature'] == 'Cold':
            predicted_score += 1
            reasons_pros.append("Cooling foods are great for Summer.")

    # Finalize
    score = round(max(0, min(10, predicted_score)), 1)
    
    status = "Medium Compatibility"
    if score >= 7: status = "High Compatibility"
    if score < 4: status = "Low Compatibility"
    
    if len(reasons_pros) == 0 and score > 6: reasons_pros.append("Good based on nutritional properties.")
    if len(reasons_cons) == 0 and score < 5: reasons_cons.append("Nutritional profiles conflict.")

    return {
        "level": status,
        "score": score,
        "pros": reasons_pros,
        "cons": reasons_cons,
        "alternatives": ["Try replacing one ingredient with Rice or Vegetables."] 
    }

@app.post("/suggest_foods")
def suggest_foods(req: SuggestionRequest):
    # Rule-Based Filtering + Scoring System (A Simple recommender)
    
    candidates = df_foods.copy()
    candidates['score'] = 10 # Start with perfect score
    
    # 1. Disease Filter
    if "diabetes" in req.disease.lower():
        # Penalize High GI
        candidates.loc[candidates['gi'] > 50, 'score'] -= 5
        
    if "bp" in req.disease.lower() or "hypertension" in req.disease.lower():
        # Penalize Salty/Processed (Not in dataset explicitly, simplified here)
        candidates.loc[candidates['type'] == 'Pickle', 'score'] = 0
        
    # 2. Season Filter
    if req.season == 'summer':
         candidates.loc[candidates['nature'] == 'Hot', 'score'] -= 3
         candidates.loc[candidates['nature'] == 'Cold', 'score'] += 2
         
    if req.season == 'winter':
         candidates.loc[candidates['nature'] == 'Cold', 'score'] -= 3
         candidates.loc[candidates['nature'] == 'Hot', 'score'] += 2
         
    # 3. Time Filter
    if req.time == 'night':
        candidates.loc[candidates['heavy'] == 1, 'score'] -= 3 # Light food at night
        candidates.loc[candidates['type'] == 'Fruit', 'score'] -= 1
        
    # Sort and pick top 5
    recommendations = candidates.sort_values(by='score', ascending=False).head(6)
    
    return {
        "suggestions": recommendations['name'].tolist(),
        "reason": f"Based on your condition ({req.disease}) and the current season ({req.season}), these foods are optimized for you."
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
