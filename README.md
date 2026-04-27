# Bar code scanner — Python + veb UI

Kamera orqali QR / shtrix-kod skanerlash va natijani **`POST /scan`** orqali yuborish. Backend **FastAPI**, frontend bitta **`static/index.html`**.

## Talablar

- Python **3.11+** (3.12 tavsiya etiladi)

## Mahalliy ishga tushirish

```bash
cd bar_code_scaner
python -m venv .venv
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Linux/macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Skaner: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- API hujjatlari: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- OpenAPI JSON: [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)

Telefonda sinash uchun HTTPS kerak bo‘ladi; tunnel (Cloudflare Tunnel, ngrok) yoki serverdagi Nginx + TLS dan foydalaning — batafsil **`DEPLOY.md`**.

## Hujjatlar

| Fayl | Mazmun |
|------|--------|
| **[API.md](API.md)** | Endpointlar, so‘rov/javob misollari, CORS |
| **[DEPLOY.md](DEPLOY.md)** | Linux, systemd, Nginx, HTTPS, Docker |

## Loyiha tuzilishi

```
app/main.py       # FastAPI ilovasi
static/index.html # Skaner UI (CDN: html5-qrcode)
requirements.txt
```

## Ixtiyoriy muhit o‘zgaruvchilari

| O‘zgaruvchi | Tavsif |
|-------------|--------|
| `SCAN_CORS_ORIGINS` | CORS: `*` yoki vergul bilan domenlar. O‘rnatilmasa — CORS yo‘q (UI va API bir hostda bo‘lsa yetarli). |
