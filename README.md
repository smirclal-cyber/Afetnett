# AFETNET
### Akıllı Afet Yönetim ve Koordinasyon Sistemi

AFETNET, afet öncesi hazırlık, afet anı koordinasyonu ve afet sonrası iyileştirme süreçlerini dijital ortamda desteklemek amacıyla geliştirilen akıllı afet yönetim sistemidir.

## Proje Hedefleri

- Afet verilerinin merkezi yönetimi
- Afet bildirimlerinin oluşturulması ve takibi
- Ekip ve kaynak koordinasyonu
- Kullanıcı ve yetkilendirme yönetimi
- Veri güvenliği ve kayıt izleme
- Genişletilebilir modüler mimari

## Teknoloji Altyapısı

| Katman | Teknoloji |
|---|---|
| Backend | Python, FastAPI |
| Database | Microsoft SQL Server |
| Frontend | Proje gereksinimlerine göre |
| Version Control | Git, GitHub |
| Project Management | Jira Scrum |

## Repository Structure

- backend/ - API ve sunucu uygulaması
- frontend/ - Kullanıcı arayüzü
- database/ - Veritabanı şemaları ve migration dosyaları
- jira-outputs/ - Jira görev çıktıları
- documentation/ - Teknik dokümantasyon
- tests/ - Otomatik testler
- scripts/ - Yardımcı otomasyon betikleri

## Development Principles

- Modüler ve sürdürülebilir kod
- Güvenli kimlik doğrulama ve yetkilendirme
- Girdi doğrulama
- Hata yönetimi ve loglama
- Test edilebilirlik
- Git üzerinden kontrollü sürüm yönetimi

## Project Status

Aktif geliştirme (`hermes-dev` branch).

- Backend (FastAPI + SQLAlchemy, 14 tablo): kimlik doğrulama, RBAC, afet/ihbar/ekip/görev/stok/yardım API'leri, AFETT-39 önceliklendirme, harita konumları ve AFAD deprem akışı entegre edildi.
- Güvenlik: `JWT_SECRET` (≥32 karakter) zorunluluğu, Argon2id parola hashleme, yapılandırılabilir CORS (`ALLOWED_ORIGINS`), güvenli `X-Request-ID` doğrulama, güvenlik HTTP başlıkları ve `/api/v1/analytics/disasters-summary` için `ekip_uyesi` kapsam kısıtlaması uygulandı.
- Frontend: modüler JS arayüzü, `sessionStorage` oturum kalıcılığı, salt okunur demo paneli ve olay/kayıt tarihi ayrımı olan afet durum raporu.
- Test sonuçları (izole SQLite): Backend `pytest` **139 geçti, 0 başarısız, 5 atlandı** (canlı MSSQL testleri ortamda `MSSQL_TEST_URL` olmadığı için atlandı). Frontend Node testleri **23 / 23 geçti**.

## Kurulum ve Test

```powershell
# Backend (izole sanal ortamda)
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -v

# Frontend testleri
node --test backend\tests\frontend\*.test.mjs
```

Ayrıntılı kurulum ve ortam değişkenleri için [backend/KURULUM.md](backend/KURULUM.md) ve [.env.example](.env.example) dosyalarına bakın.
Sunum: [documentation/AFETNET-Sunum.pptx](documentation/AFETNET-Sunum.pptx) ([SUNUM.md](documentation/SUNUM.md)) · Demo senaryosu: [documentation/DEMO-SENARYOSU.md](documentation/DEMO-SENARYOSU.md) · Jira durum özeti: [documentation/JIRA-DURUM-RAPORU.md](documentation/JIRA-DURUM-RAPORU.md).

## Veritabanı

Varsayılan geliştirme SQLite'tır. SQL Server Express için DATABASE_URL ayarlanır; ayrıntılı kurulum adımları backend/KURULUM.md dosyasındadır. Windows Authentication örneği:

```
DATABASE_URL=mssql+pyodbc://@.\SQLEXPRESS/AFETNETT_TEST?driver=ODBC+Driver+18+for+SQL+Server&Trusted_Connection=yes&TrustServerCertificate=yes
```
## Sistem Mimarisi

```mermaid
flowchart LR
    subgraph Client["Frontend (HTML / CSS / JS)"]
        UI["Operasyon Paneli<br/>(panel.js, main.js)"]
        APIJS["API İstemcisi<br/>(api.js)"]
    end

    subgraph Backend["Backend (Python / FastAPI)"]
        AUTH["JWT Auth & RBAC<br/>(Admin / Manager / Staff)"]
        ROUTER["API Routers (/api/v1)<br/>Disasters · Teams · Tasks<br/>Aid Requests · Stock"]
        ORM["SQLAlchemy ORM"]
    end

    subgraph DB["Veritabanı"]
        SQL["MSSQL / SQLite"]
    end

    UI --> APIJS
    APIJS -- "REST / JSON" --> AUTH
    AUTH --> ROUTER
    ROUTER --> ORM
    ORM --> SQL




## Branch Stratejisi, Commit Standardı ve PR Kontrol Listesi

### Branch Stratejisi
- `main`: Sadece sunuma/üretime hazır, test edilmiş stabil kod. Doğrudan `push` yapılmaz.
- `develop` / `hermes-dev`: Aktif geliştirme ve entegrasyon branch'i.
- `feature/<jira-id>-<kisa-aciklama>`: Yeni özellikler (ör. `feature/AFETT-90-stock-ui`).
- `fix/<jira-id>-<kisa-aciklama>`: Hata düzeltmeleri (ör. `fix/AFETT-84-modal-submit`).

### Commit Standardı (Conventional Commits)
Format: `<tip>(<kapsam>): <kısa açıklama>`
- `feat(stock): stok hareket ve sayım modalları eklendi`
- `fix(panel): action() yönlendirmesi ve UTF-8 karakterleri düzeltildi`
- `docs(readme): Mermaid mimari diyagramı ve API tablosu eklendi`
- `test(stock): frontend ve backend smoke testleri doğrulandı`

### Pull Request (PR) Kontrol Listesi
- [ ] Jira görev kodu (`AFETT-XX`) PR başlığında yer alıyor.
- [ ] Backend testleri (`pytest`) hatasız geçti.
- [ ] Tarayıcıda `F12` Console ve Network sekmesinde kritik hata yok.
- [ ] Geçici/debug dosyaları ve `.env` bilgileri commit'e dahil edilmedi.
- [ ] `README.md` / dokümantasyon değişikliği gerekiyorsa güncellendi.
