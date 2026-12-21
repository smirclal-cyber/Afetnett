# AFETNET • Operasyon paneli

Şahin Kuas için 17 görev. Ortak çalışma tabanı önceki altı ekranı ve Emirhan’ın API modüllerini içerir. Bunlar tekrar teslim edilecek ayrı işler değildir. Jira alt görevlerinin açıklamaları boş olduğundan üst görevlerin kapsamına göre hazırlanmıştır.

## Önizleme

GÖREV belgesinde belirtilen adımları paketteki HTML dosyasında deneyin. Bu yerel demo admin görünümünde açılır. Tarih ve konumlar örnektir. Düzenlemeler sayfa yenilendiğinde sıfırlanır. Okundu bilgisi tarayıcı izin verirse saklanır. Demoyu sıfırla ile temizlenebilir. Gerçek kayıt veya parola kullanmayın.

## FastAPI ile kullanım

Windows'ta bu klasörde yeni bir komut istemi açın. Temiz bir test veritabanı kullanın.

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m uvicorn app.main:app
```

http://127.0.0.1:8000 adresinde kayıt olun. Oturum açıp Operasyon paneli düğmesine basın. Sağlanan HTML demo verileri sunucuya eklenmez. İlk açılışta SQLite tabloları oluşturulur. Kayıt olan kullanıcının rolü ekip_uyesi olur. İlk admin rolü yetkili veritabanı yöneticisi tarafından yalnızca doğrulanmış hesaba atanmalıdır. Admin kullanıcı ekranından diğer rolleri düzenler. Örnek parola veya yerleşik yönetici hesabı yoktur. Gerçek ortama geçmeden JWT_SECRET ve DATABASE_URL değerlerini sunucu ortamında yapılandırın. Mevcut veritabanları için önce yedek ve şema uyumluluk kontrolü gerekir.

### Veritabanı seçimi

Uygulama DATABASE_URL ortam değişkenine göre SQLite veya SQL Server kullanır. Değişken yoksa yerel SQLite dosyası (afetnet_mert_v2.db) açılır. Windows PowerShell'de:

```powershell
$env:JWT_SECRET = "en-az-32-karakterlik-kendi-anahtariniz"
# SQLite
$env:DATABASE_URL = "sqlite:///./afetnet_mert_v2.db"
# SQL Server Express, Windows Authentication (parola yok)
$env:DATABASE_URL = "mssql+pyodbc://@.\SQLEXPRESS/AFETNETT_TEST?driver=ODBC+Driver+18+for+SQL+Server&Trusted_Connection=yes&TrustServerCertificate=yes"
```

Sürücü adı URL'de verilmezse ODBC Driver 18 for SQL Server kullanılır. Sertifika doğrulaması için TrustServerCertificate=yes yalnızca yerel geliştirme sunucusunda kullanılmalıdır; üretimde geçerli sertifika kullanın.

### SQL Server Express kurulumu

1. SQL Server Express'i (2019 veya üzeri) kurun. Örnek adı .\SQLEXPRESS olur.
2. Microsoft ODBC Driver 18 for SQL Server'ı kurun.
3. PyODBC, requirements.txt ile gelir (pyodbc>=5,<6).
4. Test veritabanını oluşturun (SSMS veya sqlcmd):
   `CREATE DATABASE AFETNETT_TEST;`
5. Şemayı kurun. Mevcut ve boş bir veritabanında iki yol vardır:
   - `database/schema_mssql.sql` dosyasını SSMS ile çalıştırın, veya
   - İlk uygulama açılışında tablolar boş veritabanında otomatik oluşturulur (initialize).
   Dolu bir veritabanında uygulama şemayı değiştirmez; farklıysa anlaşılır bir hata verip durur.
6. Backend'i başlatın ve bağlantıyı doğrulayın:
   `Invoke-RestMethod http://127.0.0.1:8000/api/v1/health`
   Veritabanına bağlantı açılışta bir kez doğrulanır; hata olursa uygulama açıklayıcı bir mesajla durur.

Test veritabanı dışında bir veritabanını silmeyin veya sıfırlamayın. MSSQL testleri MSSQL_TEST_URL erişilebilirse çalışır, değilse atlanır (MSSQL_SKIP=1 ile zorla atlanabilir).

## Kapsam ve sınırlar

- Konum, kategori ve olay tarihi yetkili personel tarafından harita kayıt listesinden girilir. Metin konumlar otomatik koordinata çevrilmez. Açık çevrimdışı taban Natural Earth 1:10m verisidir (public domain, naturalearthdata.com). Bu ekran saha navigasyonu amacı taşımaz. Ayrıntılı sokak haritası yalnızca kullanıcı seçerse OpenStreetMap'e koordinat gönderir. İnternet gerektirir. Hassas gerçek konumları paylaşmayın. Harita verisi © OpenStreetMap contributors, https://www.openstreetmap.org/copyright.
- Puanlama eğitim amaçlıdır. Ağırlıklar ve sınıf sınırları ekip onayı gerektirir. Gerçek acil durum kararlarında kullanılmamalıdır.
- Bildirimler açılışta, kayıt sonrası ve Yenile ile alınan görevler ve stok eşiklerinden üretilir. Geçmiş o panel oturumu süresince kalır. Okundu bilgisi kullanıcı başına tarayıcıda saklanır. Arka plan bildirimi gönderilmez.
- PDF çıktısı tarayıcının yazdırma penceresinden alınır. Raporlar mevcut afet ve görev kayıtlarını, harita formunda belirtilen tarih ve kategoriyi kullanır.
- SQLite, FastAPI TestClient ve Chromium ile yerel kontrol yapıldı. SQL Server Express üzerinde bağlantı ve şema doğrulaması yapıldı (Windows Authentication, ODBC Driver 18, AFETNETT_TEST). Diğer ekip üyelerinin sunucuları ve üretim ortamı denenmedi. Uygulama geliştirme prototipidir.

## Yeni görünüm

Üst menüde Ara veya Ctrl + K ile konum, ekip, görev ve sayfa arayın. Enter en uygun sonucu açar. Haritanın altındaki renkli etiketlere tıklayarak o grubu gösterin. Yeniden tıklamak tüm grupları açar. Masaüstünde öncelik satırlarının üzerine geldiğinizde ilgili konum vurgulanır. Kartlardaki küçük çizgi grafikler yalnızca demo verilerinin örnek değişimini gösterir. API modunda tarihsel seri bulunmadığı için bu grafikler gizlenir.

## Harita v3

Genel bakıştaki Son depremler düğmesine basın. Operasyon haritasında üç sekme bulunur.

- Kayıtlar sekmesindeki yerel Natural Earth görünümü ağ olmadan kullanılabilir. Standart önizlemede proje kayıtları örnektir.
- Saha haritası yalnızca proje konumlarını gösterir. Sokak ve Uydu katmanları aynı odak noktasında değiştirilebilir. Konum penceresinden saha haritasına geçerken formdaki değişiklikleri önce kaydedin.
- Son depremler sekmesi ayrı bir dış veri görünümüdür. Bu kayıtlar proje afetlerine dönüşmez, puanlamaya girmez ve veritabanına yazılmaz. Bir satır seçerek o konuma yaklaşabilirsiniz. Hedef simgesi Türkiye görünümüne geri döner. Yakınlaşmak için iki parmak, çift tıklama veya + düğmesini kullanın.

Kandilli kaynağı için üçüncü taraf Orhan Aydoğdu servisi kullanılır. USGS ayrı seçilebilir. Listeler birleştirilmez. Türkiye ve çevresinin 34–44° K, 24–46° D sınırlarındaki kayıtları filtrelenir. Bu alan komşu ülkeleri de kapsar. Kaynağın sunduğu süre ve kayıt sınırları geçerlidir. Boş sonuç yalnızca o filtrede o kaynaktan kayıt alınmadığını ifade eder. Cihaz saati doğru olmalıdır.

Tarayıcı sekmesi görünürken kaynak 60 saniye arayla kontrol edilir. Kaynak zamanı altta, son bağlantı bilgisi üstte görünür. 15 dakikadan eski kaynak zamanında veya 150 saniyeden uzun süre kontrol yapılamadığında gecikme uyarısı çıkar. İstek başarısızsa varsa son yanıt görünür ve durum uyarısı verilir. Yeni veri gelene kadar gösterilen sonuçlar eksik olabilir. Erken uyarı, saha sevki ve emniyet kararlarında kullanmayın.

Önizlemeyi indirip JavaScript destekli tarayıcıda açın. Telefon dosya önizleyicisi ağ erişimini engellerse Chrome ile açın. HTML dosyası ağ olmadan canlı veri alamaz. API anahtarı gerekmez. Tarayıcı çevrimiçi katmanlar için EOX'a harita parçası istekleri yapar. Harici bağlantı seçilirse koordinat OpenStreetMap'e iletilir. Dış kaynaklar sorgulanırken proje jetonu gönderilmez.

### Kaynaklar ve lisanslar

- Kandilli Rasathanesi, Orhan Aydoğdu API üzerinden. https://api.orhanaydogdu.com.tr/deprem/api-docs/ ve https://api.orhanaydogdu.com.tr/deprem/kandilli/live?limit=500
- USGS, https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson
- Sokak katmanı © OpenStreetMap katkıcıları, https://www.openstreetmap.org/copyright • Rendering © EOX ve MapServer, https://maps.eox.at/
- EOxCloudless by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025), https://cloudless.eox.at/ • CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/ • Görüntü 2025 mozaiğidir.
- Leaflet 1.9.4, BSD 2-Clause, https://leafletjs.com/ • Lisans metni leaflet.js içindedir.

Tasarım eğitim ve ticari olmayan gösterim amaçlıdır. Ticari kullanım öncesi Kandilli ve EOX izinleri ayrıca kontrol edilmelidir.

## AFAD eklemesi

Bu klasördeki AFAD.py dosyasını Python 3.12 ile çalıştırın. Windows'ta klasörün adres çubuğuna cmd yazıp Enter'a basın. Açılan pencerede aşağıdaki komutu çalıştırın.

```bat
py -3.12 AFAD.py
```

Tarayıcı otomatik açılır. Yerel sunucuyu kapatmak için Ctrl+C kullanın. Bu önizlemede proje kayıtları örnektir. Son depremler sekmesinin AFAD seçimi gerçek servisi kullanır. Aynı bağlantı FastAPI uygulamasında /api/v1/earthquakes/afad yoluna eklendi. Tek başına açılan AFETNET-AFAD.html ise 18 Aralık 2026 TSİ 21.30 arşividir. Arşivde filtreler kayıt anına göre işler.

Kaynak AFAD Deprem Dairesi Başkanlığı, https://deprem.afad.gov.tr/map ve https://deprem.afad.gov.tr/event-service . Son 100 kayıt https://servisnet.afad.gov.tr/apigateway/deprem/apiv2/event/filter?limit=100&format=json adresinden alınır. 24 saat içinde 100'den fazla deprem olursa daha eski kayıtlar görünmeyebilir. UTC zamanı Türkiye saatine çevrilir. Harita zemini önceki sürümdeki EOX'tur. Resmî uyarılar için AFAD duyurularını takip edin.

Temel harita gömülüdür. Sokak veya Uydu katmanı alınamazsa temel haritaya dönülür. Çevrimdışı AFAD arşivi sabit kayıtlar içerir.
