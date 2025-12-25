"""
Module xử lý AI sử dụng Google Gemini
Tạo bài viết review sản phẩm bằng tiếng Việt
"""
import os
from typing import Dict, Any, Optional
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AIProcessor:
    """Xử lý AI với Google Gemini để tạo nội dung"""

    REVIEW_PROMPT = """Bạn là chuyên gia viết content marketing cho sản phẩm e-commerce.

Dựa trên thông tin sản phẩm Amazon dưới đây, hãy viết một bài review hấp dẫn bằng tiếng Việt.

=== THÔNG TIN SẢN PHẨM ===
Tên sản phẩm: {title}
Giá: {price}
Đánh giá: {rating}
Số lượng review: {review_count}

Tính năng nổi bật:
{features}

Mô tả:
{description}
=========================

YÊU CẦU:
1. Viết bài review 200-300 từ bằng tiếng Việt
2. Mở đầu hấp dẫn, thu hút người đọc
3. Highlight 3-4 ưu điểm chính của sản phẩm
4. Ngôn ngữ tự nhiên, thân thiện, không quá "quảng cáo"
5. Kết thúc với call-to-action nhẹ nhàng
6. Có thể thêm emoji để sinh động hơn

ĐỊNH DẠNG OUTPUT:
Viết bài review dạng văn xuôi, chia thành các đoạn ngắn dễ đọc."""

    SUMMARY_PROMPT = """Dựa trên thông tin sản phẩm sau, hãy viết TÓM TẮT NGẮN GỌN (2-3 câu) bằng tiếng Việt:

Tên: {title}
Giá: {price}
Rating: {rating}

Tóm tắt nên bao gồm: tên sản phẩm, điểm nổi bật chính, và mức giá.
Chỉ viết 2-3 câu, không quá 50 từ."""

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model = None

        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel("gemini-2.5-flash")

    def _format_features(self, features: list) -> str:
        """Format danh sách features thành bullet points"""
        if not features:
            return "Không có thông tin"
        return "\n".join(f"• {f}" for f in features[:5])

    def _generate_content(self, prompt: str) -> Optional[str]:
        """Gọi Gemini API để generate content"""
        if not self.model:
            return None

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=1024,
                ),
            )
            return response.text
        except Exception as e:
            print(f"Gemini API Error: {e}")
            return None

    def generate_review(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """
        Tạo bài review từ thông tin sản phẩm

        Args:
            product: Dict chứa thông tin sản phẩm đã crawl

        Returns:
            Dict chứa vietnamese_review và summary
        """
        # Check API key
        if not self.api_key:
            return {
                "success": False,
                "error_code": "NO_API_KEY",
                "message": "Chưa cấu hình GEMINI_API_KEY trong file .env",
            }

        # Prepare data
        title = product.get("title", "Sản phẩm không tên")
        price = product.get("price", "Liên hệ")
        rating = product.get("rating", "Chưa có đánh giá")
        review_count = product.get("review_count", "0")
        features = self._format_features(product.get("features", []))
        description = product.get("description", "Không có mô tả")[:500]

        # Generate review
        review_prompt = self.REVIEW_PROMPT.format(
            title=title,
            price=price,
            rating=rating,
            review_count=review_count,
            features=features,
            description=description,
        )
        vietnamese_review = self._generate_content(review_prompt)

        if not vietnamese_review:
            return {
                "success": False,
                "error_code": "AI_GENERATION_FAILED",
                "message": "Không thể tạo bài review. Vui lòng thử lại.",
            }

        # Generate summary
        summary_prompt = self.SUMMARY_PROMPT.format(
            title=title,
            price=price,
            rating=rating,
        )
        summary = self._generate_content(summary_prompt)

        if not summary:
            # Fallback: tạo summary đơn giản nếu API fail
            summary = f"{title} - Giá {price}, đánh giá {rating}."

        return {
            "success": True,
            "content": {
                "vietnamese_review": vietnamese_review.strip(),
                "summary": summary.strip(),
            },
        }


# Singleton instance
ai_processor = AIProcessor()


def generate_product_review(product: Dict[str, Any]) -> Dict[str, Any]:
    """Helper function để generate review"""
    return ai_processor.generate_review(product)
