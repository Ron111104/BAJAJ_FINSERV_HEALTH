from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError
from typing import List
import os, re
from dotenv import load_dotenv

# load environment variables
load_dotenv()

app = FastAPI(title="BFHL API", version="1.0.0")

# ✅ Allow all sources (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # allow all origins
    allow_credentials=True,
    allow_methods=["*"],        # allow all methods (POST, GET, etc.)
    allow_headers=["*"],        # allow all headers
)

# Fetch details from .env
FULL_NAME = os.getenv("FULL_NAME", "ronak chordia").lower()
EMAIL = os.getenv("EMAIL", "ronak.chordia2022@vitstudent.ac.in")
ROLL_NUMBER = os.getenv("ROLL_NUMBER", "22BCE1032")
DOB_DDMMYYYY = os.getenv("DOB_DDMMYYYY", "01012000")

int_pattern = re.compile(r"^[+-]?\d+$")

def classify_and_compute(data: List[str]):
    odd_numbers, even_numbers, alphabets, specials = [], [], [], []
    total = 0

    for item in data:
        if isinstance(item, str) and int_pattern.match(item):
            try:
                val = int(item)
            except ValueError:
                raise HTTPException(status_code=422, detail=f"Numeric out of range: {item}")
            total += val
            (even_numbers if val % 2 == 0 else odd_numbers).append(item)
        elif isinstance(item, str) and item.isalpha():
            alphabets.append(item.upper())
        else:
            specials.append(item)

    letters = ''.join(token for token in alphabets)
    rev = letters[::-1]
    concat = ''.join(ch.upper() if i % 2 == 0 else ch.lower() for i, ch in enumerate(rev))

    return odd_numbers, even_numbers, alphabets, specials, str(total), concat

class InputModel(BaseModel):
    data: List[str] = Field(..., description="Array of strings")

@app.post("/bfhl")
def bfhl_endpoint(payload: InputModel):
    try:
        items = payload.data
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))

    odd_numbers, even_numbers, alphabets, specials, total_str, concat = classify_and_compute(items)
    user_id = f"{FULL_NAME.replace(' ', '_')}_{DOB_DDMMYYYY}"

    return {
        "is_success": True,
        "user_id": user_id,
        "email": EMAIL,
        "roll_number": ROLL_NUMBER,
        "odd_numbers": odd_numbers,
        "even_numbers": even_numbers,
        "alphabets": alphabets,
        "special_characters": specials,
        "sum": total_str,
        "concat_string": concat
    }

@app.get("/")
def root():
    return {"message": "BFHL FastAPI is live", "post_here": "/bfhl"}
