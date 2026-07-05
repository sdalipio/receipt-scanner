"""Pydantic response models."""

from pydantic import BaseModel


class LineItem(BaseModel):
    name: str
    price: float | None = None


class Expense(BaseModel):
    id: int
    scanned_at: str
    merchant: str | None = None
    date: str | None = None
    currency: str | None = None
    total: float | None = None
    category: str | None = None
    items: list[LineItem] = []
    has_image: bool = False


class RegisterRequest(BaseModel):
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    token: str
    email: str


class CategoryStat(BaseModel):
    category: str | None = None
    count: int
    total: float


class MonthlyPoint(BaseModel):
    month: str
    count: int
    total: float


class MerchantStat(BaseModel):
    merchant: str
    count: int
    total: float


class AnalyticsOverview(BaseModel):
    receipts: int
    total_spend: float
    avg_receipt: float


class AnalyticsSnapshot(BaseModel):
    overview: AnalyticsOverview
    monthly_trend: list[MonthlyPoint]
    categories: list[CategoryStat]
    top_merchants: list[MerchantStat]


class InsightsResponse(BaseModel):
    insights: list[str]
    generated: bool
