# 🛒 Amazon Product Analyzer

> Demo project cho vị trí AI Engineer: Crawl sản phẩm Amazon + AI tạo bài viết review tiếng Việt

## 🎯 Tính năng

- ✅ **Crawl Amazon**: Tự động lấy thông tin sản phẩm (tên, giá, rating, features...)
- ✅ **AI Content Generation**: Dùng Google Gemini tạo bài viết review tiếng Việt
- ✅ **REST API**: FastAPI với docs tự động tại `/docs`
- ✅ **Frontend Demo**: Giao diện web đẹp, dễ demo

## 📁 Cấu trúc Project

```
crawlAI/
├── main.py              # FastAPI entry point
├── requirements.txt     # Dependencies
├── .env.example         # Template API key
├── .env                 # API key thật (tự tạo)
├── app/
│   ├── __init__.py
│   ├── crawler.py       # Module crawl Amazon
│   ├── ai_processor.py  # Module Gemini AI
│   └── models.py        # Pydantic schemas
└── frontend/
    └── index.html       # Giao diện demo
```

## 🚀 Cài đặt & Chạy

### Bước 1: Cài dependencies

```bash
cd crawlAI
pip install -r requirements.txt
```

### Bước 2: Cấu hình API Key

1. Lấy Gemini API key tại: https://aistudio.google.com/app/apikey
2. Tạo file `.env`:

```bash
cp .env.example .env
```

3. Mở file `.env` và paste API key vào:

```
GEMINI_API_KEY=your_actual_api_key_here
```

### Bước 3: Chạy server

```bash
uvicorn main:app --reload
```

Server sẽ chạy tại: http://localhost:8000

## 📖 Cách sử dụng

### Option 1: Dùng Frontend (Recommended cho demo)

1. Mở trình duyệt: http://localhost:8000
2. Paste link Amazon vào ô input
3. Bấm "Phân tích"
4. Xem kết quả!

### Option 2: Dùng Swagger UI

1. Mở: http://localhost:8000/docs
2. Tìm endpoint `POST /api/analyze`
3. Click "Try it out"
4. Nhập JSON:
```json
{
  "url": "https://www.amazon.com/dp/B0BSHF7WHW"
}
```
5. Click "Execute"

### Option 3: Dùng cURL

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.amazon.com/dp/B0BSHF7WHW"}'
```

## 📋 API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/` | Frontend UI |
| GET | `/api/health` | Health check |
| POST | `/api/analyze` | Phân tích sản phẩm |
| GET | `/docs` | Swagger documentation |

## ⚠️ Lưu ý quan trọng

### Amazon Anti-bot

Amazon có hệ thống chống bot mạnh. Nếu gặp lỗi "BLOCKED_BY_AMAZON":
- Đợi vài phút rồi thử lại
- Thử link sản phẩm khác
- Sử dụng VPN nếu cần

### Link Amazon test

Một số link thường hoạt động tốt:
- https://www.amazon.com/dp/B0BSHF7WHW (Apple AirPods)
- https://www.amazon.com/dp/B09V3KXJPB (PlayStation 5)

## 🛠 Tech Stack

- **Backend**: FastAPI, Python 3.10+
- **Crawling**: Requests, BeautifulSoup4
- **AI**: Google Gemini 1.5 Flash
- **Frontend**: Vanilla HTML/CSS/JavaScript

## 🎤 Demo Tips

Khi demo cho phỏng vấn:

1. **Bật terminal** chạy server → Cho thấy bạn biết backend
2. **Mở browser** tại localhost:8000 → Cho thấy có frontend
3. **Paste link Amazon** → Execute → Kết quả hiện ra
4. **Mở /docs** → Giải thích API structure
5. **Show code** nếu được hỏi về implementation

## 📝 License

MIT - Demo project for interview purposes
