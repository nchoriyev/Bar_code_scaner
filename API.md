# API hujjati — Barcode Scanner

Backend: **FastAPI**. Interaktiv sxema va sinovlar: brauzerda **`/docs`** (Swagger UI) va **`/redoc`**.

Asosiy manzil (mahalliy ishga tushirganda): `http://127.0.0.1:8000`

---

## Autentifikatsiya

Hozirgi versiyada alohida token yo‘q. Kerak bo‘lsa, keyinchalik `Authorization` header yoki API kalit qo‘shish mumkin.

---

## CORS

Brauzerdan boshqa domen orqali chaqirish uchun muhit o‘zgaruvchisi:

| O‘zgaruvchi | Tavsif |
|-------------|--------|
| `SCAN_CORS_ORIGINS` | Vergul bilan ajratilgan ruxsat etilgan manzillar, masalan: `https://app.example.com,https://admin.example.com`. Bo‘sh qoldirsangiz, CORS middleware qo‘llanmaydi (faqat bir xil origin). `*` — barcha manzillar (faqat sinov uchun). |

---

## Endpointlar

### `GET /health`

Servis jonli ekanini tekshirish (load balancer, monitoring).

**Javob** `200 OK`:

```json
{ "status": "ok" }
```

---

### `GET /`

Skaner **veb-interfeysi** (`static/index.html`). API sxemasiga kiritilmaydi.

---

### `POST /scan`

Skanerlangan kodni yuborish.

**Sarlavhalar**

- `Content-Type: application/json`

**Tana (JSON)**

| Maydon | Tur | Majburiy | Tavsif |
|--------|-----|----------|--------|
| `code` | string | ha | Skanerlangan qiymat (kamida 1 belgi) |

**Misol so‘rov**

```http
POST /scan HTTP/1.1
Host: api.example.com
Content-Type: application/json

{"code":"5901234123457"}
```

**Muvaffaqiyatli javob** `200 OK`

```json
{
  "ok": true,
  "received_at": "2026-04-27T12:00:00.000Z",
  "code_length": 13
}
```

| Maydon | Tavsif |
|--------|--------|
| `ok` | `true` |
| `received_at` | Qabul vaqti (ISO 8601, UTC, `Z` bilan) |
| `code_length` | `code` uzunligi (belgilar soni) |

**Xato** `422 Unprocessable Entity` — JSON noto‘g‘ri yoki `code` bo‘sh / yo‘q.

Misol javob tanasi (FastAPI validatsiyasi):

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "code"],
      "msg": "String should have at least 1 character",
      "input": ""
    }
  ]
}
```

---

## Mashina o‘qiladigan sxema

- **OpenAPI JSON**: `GET /openapi.json`

Uni Postman, Insomnia yoki boshqa codegen vositalariga import qilish mumkin.

---

## Eslatmalar

- Telefon kamerasi odatda **HTTPS** talab qiladi; serverni TLS bilan joylashtiring (`DEPLOY.md`).
- Bir xil hostda UI va API bo‘lsa, qo‘shimcha CORS sozlashi shart emas.
