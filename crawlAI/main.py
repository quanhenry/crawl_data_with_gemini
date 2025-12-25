"""
Amazon Product Analyzer API
FastAPI backend để crawl Amazon và tạo bài viết bằng AI

Chạy server: uvicorn main:app --reload
Docs: http://localhost:8000/docs
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import os

from app.models import (
    AnalyzeRequest,
    AnalyzeSuccessResponse,
    AnalyzeErrorResponse,
    HealthResponse,
    ProductInfo,
    GeneratedContent,
)
from app.crawler import crawl_amazon
from app.ai_processor import generate_product_review

# ============ APP SETUP ============

app = FastAPI(
    title="Amazon Product Analyzer API",
    description="API để crawl thông tin sản phẩm Amazon và tạo bài viết review bằng AI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware - cho phép frontend gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Trong production nên giới hạn origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ API ENDPOINTS ============

@app.get("/api/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Health check endpoint
    Dùng để kiểm tra API có đang hoạt động không
    """
    return HealthResponse()


@app.post("/api/analyze", tags=["Product Analysis"])
async def analyze_product(request: AnalyzeRequest):
    """
    Phân tích sản phẩm Amazon

    - **url**: Link sản phẩm Amazon (ví dụ: https://www.amazon.com/dp/B0BSHF7WHW)

    Endpoint này sẽ:
    1. Crawl thông tin sản phẩm từ Amazon
    2. Dùng AI (Gemini) để tạo bài viết review tiếng Việt
    3. Trả về JSON chứa thông tin sản phẩm và bài viết

    **Lưu ý**: Amazon có thể block request nếu gửi quá nhiều. Nếu gặp lỗi, hãy thử lại sau vài phút.
    """
    url = request.url.strip()

    # Bước 1: Crawl Amazon (async)
    crawl_result = await crawl_amazon(url)

    if not crawl_result["success"]:
        return AnalyzeErrorResponse(
            error_code=crawl_result["error_code"],
            message=crawl_result["message"],
            original_url=url,
        )

    product_data = crawl_result["product"]

    # Bước 2: Generate AI content
    ai_result = generate_product_review(product_data)

    if not ai_result["success"]:
        return AnalyzeErrorResponse(
            error_code=ai_result["error_code"],
            message=ai_result["message"],
            original_url=url,
        )

    # Bước 3: Build response
    return AnalyzeSuccessResponse(
        product=ProductInfo(
            title=product_data.get("title", ""),
            price=product_data.get("price"),
            rating=product_data.get("rating"),
            review_count=product_data.get("review_count"),
            features=product_data.get("features", []),
            description=product_data.get("description"),
            image_url=product_data.get("image_url"),
        ),
        generated_content=GeneratedContent(
            vietnamese_review=ai_result["content"]["vietnamese_review"],
            summary=ai_result["content"]["summary"],
        ),
        original_url=url,
    )


# ============ FRONTEND SERVING ============

# Mount thư mục frontend nếu tồn tại
frontend_path = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/", tags=["Frontend"])
async def serve_frontend():
    """
    Serve trang frontend
    """
    index_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Welcome to Amazon Product Analyzer API! Docs: /docs"}


# ============ MAIN ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
