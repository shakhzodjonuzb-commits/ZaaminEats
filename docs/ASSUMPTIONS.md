# ZaaminEats — Biznes taxminlari (`docs/ASSUMPTIONS.md`)

1. **`courier_fee_beneficiary`:** Standart demo qiymati `PLATFORM` sifatida belgilangan. Admin panelida (`PATCH /api/v1/admin/pricing`) `COURIER` ga o'zgartirish mumkin.
2. **Masofa hisoblash (`DEMO_ESTIMATE`):** Tashqi routing API kaliti berilmagan holatda Haversine to'g'ri chiziq masofasi `1.28` ko'paytiruvchisi bilan taxminiy yo'l masofasi sifatida hisoblanadi va aniq `DEMO_ESTIMATE` deb belgilanadi.
3. **To'lov integratsiyasi:** Ataylab chiqarib tashlangan. Barcha buyurtmalarda `payment_status = "NOT_CONFIGURED"` bo'ladi va bazaviy CHECK constraint orqali `PAID` qiymati taqiqlanadi.
4. **PWA Kuryer joylashuvi:** Brauzer PWA fonda GPS kuzatishni kafolatlamaydi; joylashuv faqat kuryer ilovani ochiq tutganda va onlayn bo'lganda yuboriladi.
5. **Demo akkauntlar:** `app/seed.py` ichidagi demo loginlar faqat ishlab chiqish/demo muhiti uchun mo'ljallangan.
