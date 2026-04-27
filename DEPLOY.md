# Serverga joylashtirish (deploy)

Loyiha: **Python 3.11+**, **FastAPI**, **Uvicorn**. Statik skaner sahifasi va `POST /scan` bir ilovada.

---

## 1. Server tayyorlash

- Ubuntu 22.04/24.04 yoki boshqa Linux (Windows Serverda ham ishlaydi, quyidagi misollar Linux uchun).
- Domen nomi (masalan `scanner.example.com`) va ochiq **80** / **443** portlari.
- Firewall: `443/tcp` ruxsat etilgan bo‘lsin.

---

## 2. Kodni serverga ko‘chirish

```bash
sudo mkdir -p /opt/bar_code_scaner
sudo chown $USER:$USER /opt/bar_code_scaner
cd /opt/bar_code_scaner
# git clone ... yoki scp/rsync
```

Loyiha ildizida quyidagilar bo‘lishi kerak: `app/`, `static/`, `requirements.txt`.

---

## 3. Virtual muhit va paketlar

```bash
cd /opt/bar_code_scaner
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Sinov:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Brauzerda: `http://SERVER_IP:8000` — skaner ochilishi va `/scan` ishlayotganini `/docs` orqali tekshiring.

---

## 4. Systemd orqali avtomatik ishga tushirish

Fayl: `/etc/systemd/system/bar-scanner.service`

```ini
[Unit]
Description=Barcode scanner (FastAPI + Uvicorn)
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/bar_code_scaner
Environment=PATH=/opt/bar_code_scaner/.venv/bin
Environment=SCAN_CORS_ORIGINS=*
ExecStart=/opt/bar_code_scaner/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

**Eslatma:** `User`/`Group` va `WorkingDirectory` o‘z tizimingizga moslang. Productionda `SCAN_CORS_ORIGINS=*` o‘rniga aniq domenlarni yozing yoki UI bilan bir xil hostda ishlating va o‘zgaruvchini olib tashlang.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now bar-scanner.service
sudo systemctl status bar-scanner.service
```

---

## 5. Nginx (reverse proxy + HTTPS)

```bash
sudo apt update
sudo apt install -y nginx
```

Sayt konfiguratsiyasi: `/etc/nginx/sites-available/bar-scanner`

```nginx
server {
    listen 80;
    server_name scanner.example.com;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }
}
```

Faollashtirish:

```bash
sudo ln -s /etc/nginx/sites-available/bar-scanner /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

**Let’s Encrypt (HTTPS):**

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d scanner.example.com
```

Certbot konfiguratsiyani yangilab, `listen 443 ssl` qo‘shadi. Keyin skanerni `https://scanner.example.com` dan oching — kamera uchun HTTPS shart.

---

## 6. Docker (ixtiyoriy)

Loyiha ildizida `Dockerfile` bo‘lsa:

```bash
docker build -t bar-scanner .
docker run -d --name bar-scanner -p 8000:8000 \
  -e SCAN_CORS_ORIGINS="https://app.example.com" \
  bar-scanner
```

Tashqi dunyoga chiqarish uchun reverse proxy (Nginx/Caddy) orqali `443` dan proxylanishi tavsiya etiladi.

---

## 7. Tekshiruvlar ro‘yxati

- [ ] `curl -s http://127.0.0.1:8000/health` → `{"status":"ok"}`
- [ ] `curl -s -X POST http://127.0.0.1:8000/scan -H "Content-Type: application/json" -d '{"code":"test"}'` → `200` va `ok: true`
- [ ] Brauzerda `/` ochiladi, kamera ruxsati so‘raladi (HTTPS ostida)
- [ ] `/docs` ochiladi

---

## 8. Xavfsizlik qisqacha

- Productionda `SCAN_CORS_ORIGINS=*` dan qoching; faqat kerakli frontend domenlarini kiriting.
- Kerak bo‘lsa, Nginx da `limit_req` yoki WAF qo‘shing.
- Kelajakda `/scan` uchun API kalit yoki JWT qo‘shish mumkin (`API.md` da eslatilgan).
