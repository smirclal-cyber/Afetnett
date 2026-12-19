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

Initial repository structure created.

## Veritabanı

Varsayılan geliştirme SQLite'tır. SQL Server Express için DATABASE_URL ayarlanır; ayrıntılı kurulum adımları backend/KURULUM.md dosyasındadır. Windows Authentication örneği:

```
DATABASE_URL=mssql+pyodbc://@.\SQLEXPRESS/AFETNETT_TEST?driver=ODBC+Driver+18+for+SQL+Server&Trusted_Connection=yes&TrustServerCertificate=yes
```
