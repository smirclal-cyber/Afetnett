# AFETT-85 • Veritabanı Yedekleme ve Geri Yükleme Testi

AFETNET | Mert Karakaya

SQLite yedeği alınıp kaynak değiştirildikten sonra farklı bir dosyaya geri yüklenir. Stok, talep durumu, hareketler, bütünlük ve yabancı anahtarlar kontrol edilir. Bozuk dosya ve mevcut hedef de sınanır. SQL Server testi ayrıca çalıştırılmalıdır.

## İncelenecek kod

tools/backup.py, tools/demo.py, tools/mssql_lab.py, tests/test_transactions.py • test_85

Yolların API öneki /api/v1 şeklindedir. Ortak altyapı paketin tek başına çalışabilmesi için eklendi. Görev testleri bu arşive özel seçildi. README.md dosyasındaki kurulumu tamamladıktan sonra aşağıdaki komutu çalıştırın.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -k test_85_
```

## Doğrulama

Ortak projede bu göreve ait 3 kontrol geçti. SQLite çalıştırıldı. SQL Server şeması derlendi. Canlı MSSQL bağlantısı ve MSSQL yedekten dönüşü doğrulanmadı.
