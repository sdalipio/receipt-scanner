"""Receipt Scanner API.

Auth:
    POST /auth/register        create account -> {token, email}
    POST /auth/login           log in         -> {token, email}

Protected (Authorization: Bearer <token>):
    POST   /scan                   image upload -> vision extraction -> saved expense
    GET    /expenses               list the current user's expenses
    GET    /expenses/{id}/image    original receipt photo (JPEG)
    GET    /summary                totals by category
    GET    /analytics              overview, monthly trend, categories, merchants
    POST   /insights               AI-written spending insights
    DELETE /expenses/{id}          remove one (and its stored image)

Public:
    GET /health

Run:  uvicorn app.main:app --port 8000 --reload
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app import db, analytics, insights, storage, auth
from app.config import has_api_key, FRONTEND_ORIGIN
from app.vision import extract_receipt, prepare_jpeg, MissingAPIKeyError
from app.schemas import (
    Expense, CategoryStat, AnalyticsSnapshot, InsightsResponse,
    RegisterRequest, LoginRequest, AuthResponse,
)

app = FastAPI(title="Receipt Scanner API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN, "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

CurrentUser = Depends(auth.get_current_user)


# ── Public ───────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "groq_configured": has_api_key()}


@app.post("/auth/register", response_model=AuthResponse, status_code=201)
def register(body: RegisterRequest):
    return auth.register_user(body.email, body.password)


@app.post("/auth/login", response_model=AuthResponse)
def login(body: LoginRequest):
    return auth.login_user(body.email, body.password)


# ── Protected ────────────────────────────────────────────────────

@app.post("/scan", response_model=Expense)
async def scan(file: UploadFile = File(...), user: dict = CurrentUser):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "Please upload an image file.")

    raw = await file.read()
    if not raw:
        raise HTTPException(400, "Empty file.")

    try:
        jpeg = prepare_jpeg(raw)          # processed once, shared below
        extracted = extract_receipt(jpeg)
    except MissingAPIKeyError as e:
        raise HTTPException(503, str(e))
    except Exception as e:  # unreadable image / model error
        raise HTTPException(422, f"Could not read the receipt: {e}")

    image_path = storage.save_receipt_image(jpeg)
    return db.add_expense(extracted, user_id=user["id"], image_path=image_path)


@app.get("/expenses", response_model=list[Expense])
def expenses(user: dict = CurrentUser):
    return db.list_expenses(user["id"])


@app.get("/expenses/{expense_id}/image")
def expense_image(expense_id: int, user: dict = CurrentUser):
    path = storage.resolve_image(db.get_image_path(expense_id, user["id"]))
    if path is None:
        raise HTTPException(404, "No stored image for this receipt.")
    return FileResponse(path, media_type="image/jpeg")


@app.get("/summary", response_model=list[CategoryStat])
def summary(user: dict = CurrentUser):
    return db.category_summary(user["id"])


@app.get("/analytics", response_model=AnalyticsSnapshot)
def analytics_snapshot(user: dict = CurrentUser):
    return analytics.snapshot(user["id"])


@app.post("/insights", response_model=InsightsResponse)
def ai_insights(user: dict = CurrentUser):
    try:
        return insights.generate_insights(user["id"])
    except MissingAPIKeyError as e:
        raise HTTPException(503, str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(502, f"Insight generation failed: {e}")


@app.delete("/expenses/{expense_id}")
def delete(expense_id: int, user: dict = CurrentUser):
    image_path = db.delete_expense(expense_id, user["id"])
    if image_path is None:
        raise HTTPException(404, "Expense not found.")
    storage.delete_image(image_path)
    return {"deleted": expense_id}
