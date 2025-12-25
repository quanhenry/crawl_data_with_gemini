"""
Pydantic models cho request/response schemas
"""
from pydantic import BaseModel, HttpUrl
from typing import Optional, List


# ============ REQUEST MODELS ============

class AnalyzeRequest(BaseModel):
    """Request body cho endpoint /api/analyze"""
    url: str

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://www.amazon.com/dp/B0BSHF7WHW"
            }
        }


# ============ RESPONSE MODELS ============

class ProductInfo(BaseModel):
    """Thông tin sản phẩm đã crawl được"""
    title: str
    price: Optional[str] = None
    rating: Optional[str] = None
    review_count: Optional[str] = None
    features: List[str] = []
    description: Optional[str] = None
    image_url: Optional[str] = None


class GeneratedContent(BaseModel):
    """Nội dung AI tạo ra"""
    vietnamese_review: str
    summary: str


class AnalyzeSuccessResponse(BaseModel):
    """Response khi thành công"""
    status: str = "success"
    product: ProductInfo
    generated_content: GeneratedContent
    original_url: str


class AnalyzeErrorResponse(BaseModel):
    """Response khi có lỗi"""
    status: str = "error"
    error_code: str
    message: str
    original_url: Optional[str] = None


class HealthResponse(BaseModel):
    """Response cho health check"""
    status: str = "healthy"
    service: str = "Amazon Product Analyzer API"
    version: str = "1.0.0"
