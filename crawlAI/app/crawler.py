"""
Module crawl dữ liệu sản phẩm từ Amazon
Sử dụng Playwright Async API - mở browser Chrome thật, đợi load xong rồi parse HTML
"""
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional
import re


class AmazonCrawler:
    """Crawler để lấy thông tin sản phẩm từ Amazon bằng Playwright (Async)"""

    def _validate_amazon_url(self, url: str) -> bool:
        """Kiểm tra URL có phải là Amazon không"""
        amazon_patterns = [
            r'amazon\.com',
            r'amazon\.co\.',
            r'amazon\.',
            r'amzn\.to',
            r'amzn\.com',
        ]
        return any(re.search(pattern, url, re.IGNORECASE) for pattern in amazon_patterns)

    def _clean_text(self, text: Optional[str]) -> str:
        """Làm sạch text: bỏ khoảng trắng thừa"""
        if not text:
            return ""
        return " ".join(text.split()).strip()

    def _extract_product_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Trích xuất thông tin sản phẩm từ HTML"""
        product = {
            "title": None,
            "price": None,
            "rating": None,
            "review_count": None,
            "features": [],
            "description": None,
            "image_url": None,
        }

        # === TITLE ===
        title_selectors = [
            "#productTitle",
            "#title",
            "h1.a-size-large",
            "span.product-title-word-break",
        ]
        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                product["title"] = self._clean_text(element.get_text())
                break

        # === PRICE ===
        # Hỗ trợ nhiều loại tiền: $, VND, €, £, ¥, etc.
        price_found = False

        def is_valid_price(text):
            """Kiểm tra text có phải là giá tiền không"""
            if not text:
                return False
            # Chứa ký hiệu tiền tệ hoặc chữ VND, USD, EUR...
            currency_signs = ["$", "€", "£", "¥", "₹", "VND", "USD", "EUR", "GBP"]
            return any(sign in text.upper() for sign in currency_signs)

        # Cách 1: Tìm span.aok-offscreen (có chữ "k") - chứa giá đầy đủ
        aok_offscreen = soup.select_one("span.aok-offscreen")
        if aok_offscreen:
            price_text = self._clean_text(aok_offscreen.get_text())
            if is_valid_price(price_text):
                product["price"] = price_text
                price_found = True
                print(f"[DEBUG] Giá từ aok-offscreen: {product['price']}")

        # Cách 2: Tìm trong #corePriceDisplay_desktop_feature_div
        if not price_found:
            core_display = soup.select_one("#corePriceDisplay_desktop_feature_div")
            if core_display:
                offscreen = core_display.select_one("span.aok-offscreen")
                if not offscreen:
                    offscreen = core_display.select_one("span.a-offscreen")
                if offscreen:
                    price_text = self._clean_text(offscreen.get_text())
                    if is_valid_price(price_text):
                        product["price"] = price_text
                        price_found = True
                        print(f"[DEBUG] Giá từ corePriceDisplay: {product['price']}")

        # Cách 3: Tìm trong #corePrice_feature_div
        if not price_found:
            core_price = soup.select_one("#corePrice_feature_div")
            if core_price:
                offscreen = core_price.select_one("span.aok-offscreen")
                if not offscreen:
                    offscreen = core_price.select_one("span.a-offscreen")
                if offscreen:
                    price_text = self._clean_text(offscreen.get_text())
                    if is_valid_price(price_text):
                        product["price"] = price_text
                        price_found = True
                        print(f"[DEBUG] Giá từ corePrice_feature_div: {product['price']}")

        if not price_found:
            print("[DEBUG] Không tìm thấy giá!")

        # === RATING ===
        rating_selectors = [
            "#acrPopover",
            "span.a-icon-alt",
            "#averageCustomerReviews span.a-icon-alt",
            "i.a-icon-star span.a-icon-alt",
        ]
        for selector in rating_selectors:
            element = soup.select_one(selector)
            if element:
                rating_text = element.get("title") or element.get_text()
                rating_text = self._clean_text(rating_text)
                if rating_text and ("out of" in rating_text.lower() or "stars" in rating_text.lower()):
                    product["rating"] = rating_text
                    break

        # === REVIEW COUNT ===
        review_selectors = [
            "#acrCustomerReviewText",
            "#averageCustomerReviews #acrCustomerReviewText",
            "span[data-hook='total-review-count']",
        ]
        for selector in review_selectors:
            element = soup.select_one(selector)
            if element:
                product["review_count"] = self._clean_text(element.get_text())
                break

        # === FEATURES (About this item) ===
        feature_selectors = [
            "#feature-bullets ul li span.a-list-item",
            "#feature-bullets li span",
            ".a-unordered-list.a-vertical li span.a-list-item",
        ]
        for selector in feature_selectors:
            elements = soup.select(selector)
            if elements:
                for elem in elements[:10]:
                    text = self._clean_text(elem.get_text())
                    if text and len(text) > 10 and not text.startswith("{"):
                        product["features"].append(text)
                if product["features"]:
                    break

        # === DESCRIPTION ===
        desc_selectors = [
            "#productDescription p",
            "#productDescription",
            "#aplus-product-description",
            ".a-expander-content",
        ]
        for selector in desc_selectors:
            element = soup.select_one(selector)
            if element:
                desc = self._clean_text(element.get_text())
                if desc and len(desc) > 20:
                    product["description"] = desc[:1000]
                    break

        # === IMAGE URL ===
        image_selectors = [
            "#landingImage",
            "#imgBlkFront",
            ".a-dynamic-image",
            "#main-image",
        ]
        for selector in image_selectors:
            element = soup.select_one(selector)
            if element:
                img_url = element.get("data-old-hires") or element.get("src")
                if img_url and img_url.startswith("http"):
                    product["image_url"] = img_url
                    break

        return product

    async def crawl(self, url: str, headless: bool = True) -> Dict[str, Any]:
        """
        Crawl thông tin sản phẩm từ URL Amazon (Async)

        Args:
            url: Link sản phẩm Amazon
            headless: True = ẩn browser, False = hiện browser để xem

        Returns:
            Dict chứa thông tin sản phẩm hoặc error
        """
        # Validate URL
        if not self._validate_amazon_url(url):
            return {
                "success": False,
                "error_code": "INVALID_URL",
                "message": "URL không phải là link Amazon hợp lệ",
            }

        try:
            async with async_playwright() as p:
                # Mở browser Chrome
                browser = await p.chromium.launch(
                    headless=headless,
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--no-sandbox",
                    ]
                )

                # Tạo context với viewport và user agent giống browser thật
                context = await browser.new_context(
                    viewport={"width": 1920, "height": 1080},
                    user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    locale="en-US",
                )

                # Mở trang mới
                page = await context.new_page()

                # Navigate đến URL và đợi load
                print(f"[Crawler] Đang mở trang: {url}")
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)

                # Đợi thêm để JavaScript render
                print("[Crawler] Đợi trang load hoàn tất...")
                await page.wait_for_timeout(3000)

                # Scroll xuống để trigger lazy loading
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                await page.wait_for_timeout(1000)

                # Lấy HTML sau khi đã render
                html_content = await page.content()

                # Đóng browser
                await browser.close()

                # Check CAPTCHA
                if "captcha" in html_content.lower() and "enter the characters" in html_content.lower():
                    return {
                        "success": False,
                        "error_code": "CAPTCHA_REQUIRED",
                        "message": "Amazon yêu cầu xác thực CAPTCHA. Thử lại sau vài phút.",
                    }

                # DEBUG: Lưu HTML ra file để kiểm tra
                with open("debug_page.html", "w", encoding="utf-8") as f:
                    f.write(html_content)
                print("[DEBUG] Đã lưu HTML vào debug_page.html")

                # Parse HTML bằng BeautifulSoup
                print("[Crawler] Đang parse HTML...")
                soup = BeautifulSoup(html_content, "html.parser")

                # Extract product info
                product = self._extract_product_info(soup)

                # Validate
                if not product["title"]:
                    return {
                        "success": False,
                        "error_code": "PARSE_ERROR",
                        "message": "Không thể trích xuất thông tin. Có thể trang đã thay đổi cấu trúc.",
                    }

                print(f"[Crawler] Thành công! Sản phẩm: {product['title'][:50]}...")
                return {
                    "success": True,
                    "product": product,
                }

        except PlaywrightTimeout:
            return {
                "success": False,
                "error_code": "TIMEOUT",
                "message": "Trang load quá chậm (timeout 30s).",
            }
        except Exception as e:
            return {
                "success": False,
                "error_code": "UNKNOWN_ERROR",
                "message": f"Lỗi: {str(e)}",
            }


# Singleton instance
crawler = AmazonCrawler()


async def crawl_amazon(url: str, headless: bool = True) -> Dict[str, Any]:
    """
    Helper function để crawl Amazon (Async)

    Args:
        url: Link sản phẩm
        headless: True = ẩn browser, False = hiện browser
    """
    return await crawler.crawl(url, headless=headless)
