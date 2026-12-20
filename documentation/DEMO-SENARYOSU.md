# AFETNET — Canlı Demo Senaryosu

Bu senaryo izole bir demo SQLite veritabanı ile çalıştırılır; `afetnet_mert_v2.db` veya canlı veritabanı kullanılmaz.

## 1. Hazırlık

```powershell
cd C:\Users\User\Afetnett\backend
$env:JWT_SECRET = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))")
$env:DATABASE_URL = "sqlite:///./demo_sunum.db"
.\.venv\Scripts\python.exe -m tools.seed_demo_ui --db .\demo_sunum.db
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

> Komut çıktısında gösterilen tek seferlik parolayı not edin (veya kendi belirlediğiniz ≥12 karakterlik `DEMO_PASSWORD` ortam değişkenini verin).

Tarayıcıda açın: `http://127.0.0.1:8000`

## 2. Örnek Kullanıcılar (4 Rol)

| Rol | E-posta | Yetki Özeti |
|---|---|---|
| `admin` | `admin@example.com` | Tüm yönetim, rol değiştirme, silme, depo/stok, raporlama |
| `yonetici` | `yonetici@example.com` | Ekip oluşturma/düzenleme, depo/ürün, sayım, kullanıcı listeleme |
| `operator` | `operator@example.com` | Afet CRUD, ihbar/talep kararı, ekip atama, görev, stok giriş/çıkış |
| `ekip_uyesi` | `uye1@example.com` | Kendi ekibi/görevleri, kendi ihbar/talepleri, kapsamlı afet özeti |
| `ekip_uyesi` | `uye2@example.com` | İkinci ekip üyesi (erişim ayrımını göstermek için) |

## 3. Örnek Afetler ve Kritik Stoklar

- **Bolu Merkez Sel Felaketi** — Harita konumu (`40.7350, 31.6061`), tarih `2026-12-18`, `Karadeniz Arama Kurtarma` (`uye1`) atanmış.
- **Van Erciş Depremi** — Harita konumu (`39.0287, 43.3596`), tarih `2026-12-19`, `Doğu Sağlık Ekibi` (`uye2`) atanmış.
- **İzmir Çeşme Orman Yangını** — Harita konumu (`38.3236, 26.3029`), tarih `2026-12-20`, henüz ekip atanmamış.
- **Ankara Merkez Depo stok durumu:**
  - İçme Suyu: `120 litre` (eşik `50` → normal)
  - Aile Çadırı: `12 adet` (eşik `20` → **kritik uyarı**)
  - Battaniye: `25 adet` (eşik `30` → **kritik uyarı**)

## 4. Adım Adım Gösterim Akışı (8–10 Dakika)

1. **Giriş ve Güvenlik (`admin`):**
   - `admin@example.com` ile giriş yapın; sayfa yenilemede `sessionStorage` ile oturumun korunduğunu gösterin.
   - `Kullanıcılar` sekmesinde parola hash'lerinin dışarı verilmediğini vurgulayın.
2. **Afetler ve İhbarlar (`admin` / `operator`):**
   - Yeni afet oluşturun (örn. *Trabzon Heyelan*), `İhbarlar` ekranında bağlantılı ihbarları gösterin.
3. **Operasyon Paneli — Genel Bakış ve Bildirimler:**
   - KPI kartlarını (afet sayısı, aktif ihbar, müsait/atanmış ekip, kritik stok, yüksek öncelik) gösterin.
   - `Bildirimler` sekmesinde kritik stok ve görev bildirimlerini inceleyin.
4. **Harita ve Canlı Deprem Verisi:**
   - `Operasyon haritası` → `Kayıtlar`, `Saha haritası` ve `Son depremler` sekmelerini açın.
   - `AFAD` canlı deprem verisi veya çevrimdışı durum uyarısını gösterin (erken uyarı değildir).
5. **Önceliklendirme (`AFETT-39`):**
   - `Puan` penceresinde `P = 0.35A + 0.30K + 0.25Y + 0.10I` hesabını ve `Düşük / Orta / Yüksek` sınıflandırmasını gösterin.
6. **Ekip Atama ve Görev Tamamlama (`operator` → `uye1`):**
   - `Ege Lojistik Destek` ekibini bir afete atayın.
   - `uye1@example.com` ile giriş yapın; `Tahliye hattı kontrolü` görevini `Devam ediyor` → `Tamamlandı` durumuna geçirin.
   - Görev geçmişinin (`task_history`) kaydedildiğini ve tamamlanan görevin yeniden açılamadığını gösterin.
7. **Yardım Talebi ve Stok Hareketi (`operator` / `admin`):**
   - `uye1`'in `bekliyor` durumundaki `İçme Suyu (20 litre, kritik)` talebini onaylayın ve `Ankara Merkez Depo`'dan karşılayın.
   - Stok bakiyesinin `120 → 100 litre` olarak düştüğünü ve `stock_movements` kaydının oluştuğunu doğrulayın.
8. **Raporlama ve `ekip_uyesi` Erişim Sınırı:**
   - `Raporlar` ekranında **Olay tarihi** (`o.day`) ve **Kayıt tarihi** (`o.created_at`) sütunlarını, tarih/kategori filtresini ve `PDF / Yazdır` çıktısını gösterin.
   - `uye1@example.com` hesabında **yalnızca Bolu** afetinin özetinin göründüğünü; Van ve İzmir özetlerinin gizlendiğini vurgulayın.
   - `uye1`'in `Kullanıcılar` sekmesini göremediğini ve `PATCH /users/.../role` / `GET /analytics/disasters` uçlarının `403` döndüğünü belirtin.
