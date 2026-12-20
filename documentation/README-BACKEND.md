# AFETNET | Mert Karakaya • Veritabanı ve stok işlemleri

Bu paket 12 görev için ortak çalışan bir Python projesidir. Yalnızca bir kopya kurun. Her Jira arşivi aynı altyapıyla bağımsız çalışır. Göreve ait dosya ve testleri GOREV.md gösterir.

## Windows'ta hızlı kontrol

Arşivi tamamen çıkarın. Bu dosyanın bulunduğu klasörde PowerShell açın. Python 3.12 ile aşağıdaki komutları çalıştırın. Kurulum sırasında internet gerekir. Testler ve örnek senaryo yereldir.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m tools.demo
```

Senaryoda 10 litre su girer, onaylı talebe 3 litre verilir. Yedek anında 7 litre vardır. Sonradan 5 litre daha girer. Geri yüklenen ayrı kopyada 7 litre ile ilk iki hareket görülmelidir. İşlem, geçici klasörde üretilen örnek verilerle yürür.

## API'yi denemek için

Bu sürümde ortak AFETNET API kodu ve kullanıcı, afet, ihbar gibi bağımlılıklar bulunur. Başka kişilerin arayüz teslimleri pakete eklenmedi. Yerel test için boş bir klasörden çıkarılmış proje kullanın. DATABASE_URL ayarlanmışsa veya üst dizinde .env varsa önce bağlantı hedefini kontrol edin. İlk yönetici komutu sadece varsayılan boş yerel kullanıcı tablosunda çalışır.

```powershell
.\.venv\Scripts\python.exe -m tools.admin
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Tarayıcıda http://127.0.0.1:8000/docs adresini açın. POST /api/v1/auth/login üzerinden kendi belirlediğiniz e-posta ve parolayla giriş yapın. access_token değerini Authorize alanına girin. Durdurmak için Ctrl+C kullanın. Varsayılan dosya afetnet_mert_v2.db olur. Testler bu dosyayı kullanmaz.

### Örnek stok işlemi

Aşağıdaki yollar /api/v1 altındadır. POST yanıtlarındaki gerçek kimlikleri kullanın. Örnekte her iki kimlik 1 kabul edildi.

| Yöntem ve yol | İstek gövdesi |
|---|---|
| POST /warehouses | `{"name":"Merkez"}` |
| POST /products | `{"name":"Su","unit":"litre"}` |
| POST /stock/movements | `{"warehouse_id":1,"product_id":1,"kind":"giris","quantity":10,"reference":"GIRIS-001"}` |
| POST /stock/movements | `{"warehouse_id":1,"product_id":1,"kind":"cikis","quantity":3,"reference":"CIKIS-001"}` |
| GET /stock/levels | 7 litre kalır. |
| GET /stock/movements | Son işlem en üsttedir. |

### Kapsam ve kararlar

Jira alt görevlerinde ayrıntılı kabul ölçütü bulunmadığı için üst görevler ve mevcut AFETNET API sözleşmesi esas alındı. Önceki altı görevin bağımsız modeli farklı alanlar ve roller kullanıyor. Bu sürüm yeni ve ayrı bir şema gerektirir. Eski kayıtları taşımaz. Başlangıçta mevcut tablo ve sütun adlarını kontrol eder. Farklı tablo yapısı bulunursa işlem durur. Bu kontrol tüm kısıtların veya veri tiplerinin aynı olduğunu garanti etmez.

- Roller admin, yonetici, operator ve ekip_uyesi. Yönetim ekipleri, üyeleri, depoları ve ürünleri tanımlar. Operatör de stok hareketi yapabilir, talep kararı verebilir. Üye kendi taleplerini ve yetkili olduğu görevleri görür.
- Puanlar 0–100 aralığındadır. Geçmişte faktörler, kaydeden kişi ve UTC zamanı saklanır. Karar desteği eğitim amaçlıdır.
- Ürün adı ve birim birlikte benzersizdir. Talep ve sayım ürün kartı yoksa oluşturur. Miktar tam sayıdır. Birim dönüştürme yapılmaz.
- Talep bekliyor durumundan onaylandi veya reddedildi durumuna geçer. Karşılamada PATCH /aid-requests/{id}/status gövdesi `{"status":"karsilandi","warehouse_id":1}` olmalıdır. Önceki istemciler bu adımda artık depo kimliği göndermelidir. Talep bir depodan, bir defada ve tam karşılanır. Hata durumunda talep, miktar ve hareket birlikte geri alınır.
- Her giriş ve çıkış için benzersiz reference kullanılır. Sayım için PUT /stock/levels mutlak miktar alır. Mevcut stokta son okunan version değerini expected_version olarak gönderin. Bu alan geriye uyumluluk için isteğe bağlıdır. Miktar değişirse fark kaydedilir. Eşzamanlı yazma çakışmasında 409 alınırsa veriyi yeniden okuyun.
- API, hareket kaydını güncelleme ve silme yolu sunmaz. SQLAlchemy tekil kayıt değişikliğini engeller. Doğrudan SQL erişimi için yetkileri veritabanı yöneticisi ayrıca sınırlandırmalıdır.

## SQLite dosyalarını yedekleme

Varsayılan yerel veritabanı oluşturulduktan sonra çalıştırın. Her iki komut da yeni dosya ister. Önce bütünlük ve yabancı anahtar kontrolleri yapılır. Hedef dosya sistemi sabit bağlantıları desteklemelidir. Yedekleri gizli tutun, Jira'ya gerçek veritabanı veya yedek yüklemeyin.

```powershell
.\.venv\Scripts\python.exe -m tools.backup backup afetnet_mert_v2.db deneme_yedek.db
.\.venv\Scripts\python.exe -m tools.backup restore deneme_yedek.db deneme_kurtarilan.db
```

## Ayrı SQL Server doğrulaması

Bu teslimde gerçek MSSQL çalıştırması yapılmadı. schema_mssql.sql, SQLAlchemy ile derlenen şema çıktısıdır. Aşağıdaki betik tabloları kendisi oluşturur. SQL dosyasını önceden çalıştırmayın.

Not: Sonraki entegrasyon turunda SQL Server Express üzerinde gerçek bağlantı ve şema doğrulaması yapıldı (bkz. KURULUM.md). Bu bölümdeki laboratuvar betiği ayrı ve izole bir örnek gerektirmeye devam eder.

Yetkili ve izole SQL Server 2019+ test örneği, Windows kimlik doğrulaması, geçerli sunucu sertifikası ve Microsoft ODBC Driver 18 gerekir. Sunucu adı ve sertifika eşleşmelidir. SQL Server hizmeti varsayılan yedek, veri ve günlük dizinlerine yazabilmelidir. İşlem için veritabanı oluşturma, yedekleme, geri yükleme ve bütünlük denetimi yetkileri gerekir. Tek veri ve tek günlük dosyası olan bir örnek kullanın.

```powershell
.\.venv\Scripts\python.exe -m tools.mssql_lab --server "SUNUCU_ADI" --create-lab
```

SUNUCU_ADI yerine kendi test sunucunuzu yazın. Betik iki yeni AFETNET_LAB_ adlı veritabanı ve bir .bak oluşturur. Üretim sisteminde çalıştırmayın. Gerçek kayıt kullanmaz. İşlem geri alma, COPY_ONLY ve CHECKSUM ile yedek, VERIFYONLY, ayrı dosyalara geri yükleme, CHECKDB ve stok karşılaştırması yapar. Başarı mesajı gelmeden testi geçti saymayın. Oluşan nesneleri otomatik silmez. Deney sonunda yazdırılan adları sunucu yöneticisiyle kontrol edin.
