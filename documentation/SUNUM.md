# AFETNET — Proje Sunumu Özeti

## 1. Problem ve Amaç
Afet öncesi hazırlık, afet anı koordinasyonu ve afet sonrası iyileştirme süreçlerinde afet kayıtları, ihbarlar, müdahale ekipleri, görevler ve yardım/stok hareketlerinin tek ve güvenli bir platformda yönetilmesini sağlamak.

## 2. Mimari ve Teknoloji Yığını
| Katman | Teknoloji |
|---|---|
| Backend API | Python 3.12, FastAPI, Pydantic v2 |
| Veritabanı & ORM | SQLAlchemy 2, SQLite (geliştirme), Microsoft SQL Server Express (`pyodbc` + ODBC 18), Alembic |
| Güvenlik | Argon2id parola hashleme, HS256 JWT (`JWT_SECRET` ≥ 32 karakter), RBAC (4 rol) |
| Frontend | Modüler vanilla JS (`api.js`, `auth.js`, `main.js`, `panel.js`, `leaflet.js`) |
| Test | `pytest`, `httpx`, Node test runner (`node --test`) |

## 3. Tamamlanan Modüller
- **Kimlik doğrulama ve yetkilendirme:** Kayıt, giriş, `/auth/me`, 4 rol (`admin`, `yonetici`, `operator`, `ekip_uyesi`).
- **Afet ve ihbar yönetimi:** CRUD uçları, ihbar-afet bağlantısı, durum takibi.
- **Ekip ve görev koordinasyonu:** Ekip üyelikleri, afet atamaları, durum geçiş makinesi ve görev geçmişi.
- **Yardım talebi ve stok defteri:** Depo/ürün kartları, değiştirilemez stok hareket defteri, iyimser kilitleme (`version`), kritik stok uyarıları.
- **AFETT-39 önceliklendirme:** `P = 0.35A + 0.30K + 0.25Y + 0.10I` formülü, `dusuk` / `orta` / `yuksek` eşikleri (50/75), yardım taleplerinde ayrı `kritik` öncelik alanı.
- **Harita ve AFAD akışı:** Koordinat/kategori/olay tarihi kaydı (`/locations`), harita katmanları, salt okunur `/earthquakes/afad` akışı.
- **Raporlama ve operasyon paneli:** Olay tarihi & kayıt tarihi ayrımı, kategori/tarih filtreleme, PDF/yazdırma çıktısı ve rol kapsamlı `/analytics/disasters-summary` ucu.
- **Gözlemlenebilirlik ve güvenlik:** Yapılandırılabilir CORS (`ALLOWED_ORIGINS`), JSON logging, `X-Request-ID` doğrulama, global 500 handler ve temel güvenlik HTTP başlıkları.

## 4. Bu Turda Çözülen Kritik Sorunlar
1. **MSSQL bağlantı havuzu hatası (`backend/app/db.py`):** `pool_size`, `max_overflow`, `pool_timeout` parametreleri ODBC URL yerine `create_engine(...)` argümanlarına taşındı; karakter kodlama bozulması düzeltildi.
2. **Yetkilendirme kapsamı (`backend/app/api/analysis.py`):** `/api/v1/analytics/disasters-summary` ucu `ekip_uyesi` için yalnızca kendi ekibine veya kendisine görev atanmış afetleri ve kendi kapsamındaki sayımları döndürecek şekilde sınırlandırıldı. `/api/v1/analytics/disasters` yalnızca `Staff` yetkili kaldı.
3. **Şema / migration uyumluluğu:** `migrate_sqlite.py` içinde eski `disasters` kayıtları için `created_at` backfill eklendi; `database/schema_mssql.sql` ORM DDL çıktısıyla birebir eşitlendi (`disasters.created_at`); `alembic.ini` UTF-8 BOM hatası düzeltildi.
4. **Frontend rapor ekranı (`frontend/panel.js`):** `Olay tarihi` (`o.day`) ve `Kayıt tarihi` (`o.created_at`) ayrıldı; tarih filtreleriyle uyumlu hale getirildi; `?` yerine `—` gösterimi ve demo fallback eklendi.
5. **Depo güvenliği (`.gitignore`):** `*.db`, `*.bak` ve `jira-outputs/_*` desenleri eklendi; mevcut yerel DB, yedek ve geçici dosyalar silinmeden korundu.

## 5. Doğrulanmış Test Sonuçları
- **Backend (`pytest`, izole SQLite):** **139 geçti, 0 başarısız** (canlı MSSQL hariç).
- **Canlı E2E API + 4 Rol Doğrulaması (`e2e_verify.py`):** **33 / 33 geçti** (afet → ihbar → konum → öncelik → ekip atama → görev tamamlama → yardım talebi onay/karşılama → stok hareketi ve kritik uyarılar → 4 rol erişim sınırları).
- **AFAD canlı deprem akışı:** `GET /api/v1/earthquakes/afad` → **HTTP 200 (100 olay)**.
- **Canlı MSSQL (`.\SQLEXPRESS / AFETNETT_TEST`, salt okunur):**
  - `test_live_connection_and_pragma_not_used`: **Geçti**
  - `test_live_priority_band_matches_current_levels`: **Geçti**
  - `test_configured_database_is_the_test_database`: **Geçti**
  - `test_initialize_accepts_live_schema`: **Başarısız (beklenen)** — canlı `disasters` tablosunda `created_at` sütunu eksik (`ALTER`/`DROP` uygulanmadı, onay bekliyor).
  - `test_api_roundtrip_on_mssql`: **Çalıştırılmadı** (`DELETE FROM` içerdiği ve şema henüz güncellenmediği için).
- **MSSQL şema eşleşmesi:** `database/schema_mssql.sql` = ORM `ddl()` (**fark yok**).
- **Frontend (`node --test`):** **23 / 23 geçti**; `frontend/panel.js` sözdizimi kontrolü başarılı.

## 6. Kalan Açık Kalemler
- Canlı `AFETNETT_TEST` MSSQL şemasına `disasters.created_at` eklenmesi ve ardından roundtrip testinin çalıştırılması (onay bekliyor).
- Jira bağlantısı/eklentisi sağlandığında doğrulanmış kartların Jira üzerinde güncellenmesi.
- `hermes-dev` değişikliklerinin commit/push edilmesi (onay bekliyor) ve `main` branch'e merge (ayrı onay gerektirir).

## 7. Dosyalar
- Gerçek PowerPoint sunumu: `documentation/AFETNET-Sunum.pptx`
- Demo betiği: `backend/tools/seed_demo_ui.py`
- Adım adım demo senaryosu: `documentation/DEMO-SENARYOSU.md`
