# ZaaminEats

**Zomin (Jizzax viloyati) uchun ko'p tomonlama taom yetkazib berish platformasi (Demo: to'lov integratsiyasiz).**

- **Yagona Netlify sayt (SPA):**
  - `/` — Mijoz ilovasi (mobile-first, pastki navigatsiya, katta taom rasmlari, qidiruv, suzuvchi savat, bottom sheet, jonli timeline, dark/light mode)
  - `/restaurant` — Restoran hamkor kabineti
  - `/courier` — Kuryer ilovasi
  - `/admin` — Admin paneli
- **Backend (Render + FastAPI + PostgreSQL + Alembic):** `https://zaamineats.onrender.com` (API: `/api/v1`, docs: `/docs`)
- **To'lov chegarasi:** Demoda to'lov tizimi o'chirilgan. `"Demo: to'lov olinmaydi"` xabari ko'rsatiladi va `payment_status` har doim `NOT_CONFIGURED` bo'ladi.

## 1. Tezkor ishga tushirish (Lokal — Docker Compose)

```bash
cp .env.example .env
make compose-up
```

Frontend alohida ishga tushirish:

```bash
cd frontend
npm install
VITE_API_BASE_URL=http://localhost:8000/api/v1 npm run dev
```

## 2. Demo akkauntlar (Faqat development/demo uchun!)

> **Diqqat:** Quyidagi parollar faqat demo muhiti uchun. Production'da `.env` orqali almashtiring.

| Rol | Email | Standart parol (`.env.example`) |
| --- | --- | --- |
| `SUPER_ADMIN` | `admin@zaamineats.uz` | `ChangeMeAdmin!2026` |
| `RESTAURANT` | `oshxona@zaamineats.uz` | `ChangeMeRest!2026` |
| `COURIER` | `kuryer@zaamineats.uz` | `ChangeMeCourier!2026` |
| `CUSTOMER` | `mijoz@zaamineats.uz` | `ChangeMeCustomer!2026` |

## 3. Netlify va Render'ga deploy

### Backend (Render)
1. `render.yaml` orqali Blueprint'ni ulang (`zaamineats-api` + `zaamineats-db` PostgreSQL).
2. Environment variables'ga `NETLIFY_IDENTITY_SITE_URL`, `NETLIFY_IDENTITY_JWT_SECRET`, va `CORS_ORIGINS` qiymatlarini kiriting.
3. Container ishga tushganda avtomatik `alembic upgrade head && python -m app.seed` bajariladi.

### Frontend (Netlify)
1. Netlify'da **Site Settings → Identity → Enable Identity**.
2. Google OAuth uchun **Identity → Registration → External providers → Google** ni yoqing (rasmiy `@netlify/identity` SDK ishlatiladi).
3. Environment variables'ga qo'shing:
   - `VITE_API_BASE_URL=https://zaamineats.onrender.com/api/v1`
   - `VITE_NETLIFY_IDENTITY_SITE_URL=https://<sizning-sayt>.netlify.app/.netlify/identity`
4. `netlify.toml` avtomatik `frontend/dist` ni build qiladi va `/`, `/restaurant`, `/courier`, `/admin` yo'llarini SPA sifatida yo'naltiradi.

## 4. Testlar

```bash
cd backend && python3 -m unittest discover -s tests -v
```
