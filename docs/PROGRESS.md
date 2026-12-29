# ZaaminEats — `docs/PROGRESS.md`

> SKILL.md va foydalanuvchi talablari bo'yicha halol ijro holati (2026-12-29).

## Yaratilgan va tekshirilgan (Sandbox ichida)

- [x] **Loyiha tuzilmasi:** `backend/`, `frontend/`, `deploy/`, `docs/`, `netlify.toml`, `render.yaml`, `.env.example`, `Makefile`, `README.md`.
- [x] **Brend va logotiplar:** Foydalanuvchi yuklagan 3 ta ko'k-oq ZaaminEats logotipi `frontend/public/brand/` ga joylandi va `BrandLogo` komponentida ishlatildi.
- [x] **Backend domen modullari (Python 3.11 + FastAPI + SQLAlchemy 2.x):**
  - [x] `app/core/config.py` (PostgreSQL URL normalization, env vars)
  - [x] `app/core/security.py` (Netlify Identity HS256 JWT + `/user` remote verification + Argon2id/PBKDF2)
  - [x] `app/modules/pricing/service.py` (Exact Decimal UZS hisoblash, `food_service_rate=1%`, `S`, `K`, `U`, `M_vehicle`, `courier_service_rate`, `courier_fee_beneficiary=PLATFORM`, `DEMO_ESTIMATE`)
  - [x] `app/modules/orders/state_machine.py` (Barcha ruxsat etilgan o'tishlar, RBAC, `NOT_CONFIGURED` to'lov cheklovi)
  - [x] `app/modules/dispatch/service.py` (Weighted kuryer dispetcherlik algoritmi)
  - [x] `app/main.py` (Barcha `/api/v1/` endpointlar, auto-demo background simulyator, SSE live stream)
- [x] **PostgreSQL + Alembic migratsiyalar:** `migrations/env.py`, `migrations/versions/0001_initial_schema.py`, idempotent `app/seed.py`.
- [x] **Demo ma'lumotlar:** 8 ta Zomin demo restoran/cafe, har birida 3 ta kategoriya va 10–12 ta taom (85+ taom), 4 ta demo kuryer, 4 ta rol bo'yicha demo akkauntlar.
- [x] **Backend unit testlari bajarildi:** `python3 -m unittest discover -s tests -v` → **14/14 OK (0.179s)**.
- [x] **Frontend yagona Netlify sayt (React + TypeScript + Tailwind + Inter + Dark/Light):**
  - [x] `/` Mijoz ilovasi (`CustomerApp.tsx`) — pastki navigatsiya, katta taom rasmlari, kategoriya chiplari, qidiruv, suzuvchi savat, bottom sheet checkout, skeleton, `"Demo: to'lov olinmaydi"`, jonli buyurtma timeline'i.
  - [x] `/restaurant` Restoran hamkor ilovasi (`RestaurantApp.tsx`).
  - [x] `/courier` Kuryer ilovasi (`CourierApp.tsx`).
  - [x] `/admin` Admin paneli (`AdminApp.tsx`) — KPI, rol tasdig'i (`RESTAURANT`/`COURIER`), tarif sozlamalari, audit jurnali.
  - [x] `AuthModal.tsx` — `@netlify/identity` Google OAuth + email/parol.
- [x] **Git commit:** Quyida ko'rsatilgan lokal Git repo yaratildi va barcha fayllar commit qilindi.

## Tashqi muhit sababli ushbu sandbox'da ishga tushirib bo'lmagan bandlar

> Sandbox'da outbound internet, PostgreSQL server, `npm install`, `pip install` va headless Chromium yo'q.

- [ ] `npm install && npm run build && npm run typecheck` — foydalanuvchi mashinasida yoki Netlify CI'da ishga tushirilishi kerak.
- [ ] `alembic upgrade head && python -m app.seed` — PostgreSQL bazasi (`DATABASE_URL`) ulangan Render/Docker muhitida ishga tushirilishi kerak.
- [ ] Playwright / 360px & 1440px skrinshot tekshiruvi — brauzer va dev server ishga tushadigan muhitda bajarilishi kerak.
- [ ] Jonli Netlify Identity Google OAuth sinovi — foydalanuvchining Netlify sayti (`VITE_NETLIFY_IDENTITY_SITE_URL`, `NETLIFY_IDENTITY_JWT_SECRET`) sozlangandan keyin tekshirilishi kerak.
