# ZaaminEats — Arxitektura (`docs/ARCHITECTURE.md`)

- **Frontend:** Yagona Netlify SPA (`frontend/`), React 18 + TypeScript + Vite + Tailwind CSS + `@netlify/identity`. Barcha 4 bo'lim bitta saytda:
  - `/` — Mijoz ilovasi
  - `/restaurant` — Restoran hamkor kabineti
  - `/courier` — Kuryer ilovasi
  - `/admin` — Admin paneli
- **Backend:** Modulli monolit FastAPI (`backend/`), SQLAlchemy 2.x, Alembic, PostgreSQL.
- **Autentifikatsiya:** `@netlify/identity` (Google OAuth + email/parol). Backend `Authorization: Bearer <jwt>` tokenini server tomonda `NETLIFY_IDENTITY_JWT_SECRET` (HS256) yoki `NETLIFY_IDENTITY_SITE_URL/user` orqali tekshiradi.
- **Avto-demo oqim:** `AUTO_DEMO_ENABLED=true` bo'lganda buyurtma yaratilishi bilan FastAPI async background task uni `ACCEPTED -> PREPARING -> READY_FOR_PICKUP -> COURIER_ASSIGNED (eng yaqin bo'sh demo kuryer) -> PICKED_UP -> ON_THE_WAY -> DELIVERED` bosqichlaridan o'tkazadi.
- **Jonli yangilanish:** SSE (`/api/v1/orders/{id}/events`) + polling fallback.
