# AFETT-39 • Önceliklendirme Kriterleri

Eğitim amaçlı karar desteği. Gerçek acil durum kararlarında kullanılmamalıdır.

## Formül

P = 0.35A + 0.30K + 0.25Y + 0.10I

| Sembol | Faktör | Girdi | Normalizasyon | Ağırlık |
|---|---|---|---|---|
| A | Etkilenen kişi sayısı | `affected` (0 ve üzeri tam sayı) | min(affected, 100000) / 100000 × 100 | 0.35 |
| K | Yaralı ve acil ihtiyaç | `injured`, `urgency` (0-5) | (yaralı + aciliyet) / 2 | 0.30 |
| Y | Altyapı hasarı | `infrastructure` (0-5) | infrastructure / 5 × 100 | 0.25 |
| I | Etki/yayılım alanı | `spread` (0-5) | spread / 5 × 100 | 0.10 |

Yaralı normalizasyonu: min(injured, 10000) / 10000 × 100.
Aciliyet normalizasyonu: urgency / 5 × 100.
K faktörü iki bileşenin ortalamasıdır: K = (Kyaralı + Kaciliyet) / 2.

Kod: `backend/app/scoring.py` içindeki `WEIGHT_*`, `HIGH_THRESHOLD`,
`MEDIUM_THRESHOLD`, `AFFECTED_CAP`, `INJURED_CAP`, `SCALE_CAP` sabitleri tek kaynaktır.

## Sınıflar ve eşikler

| Sınıf | Aralık (puan) | Kod değeri |
|---|---|---|
| High | 75.00 - 100 | `yuksek` |
| Medium | 50.00 - 74.99 | `orta` |
| Low | 0 - 49.99 | `dusuk` |

Puan `round()` ile 0-100 tam sayısına dönüştürülür; sınıf tek bir yerde
(`level()`) hesaplanır ve her zaman tek bir sonuç döndürür.

## Doğrulama

- Ağırlıklar `validate_weights()` ile kontrol edilir ve modül içe aktarılırken
  (uygulama başlangıcı) çalıştırılır: her ağırlık 0-1 arasında, toplam 1.0
  (kayan nokta toleransı 1e-9).
- Geçersiz girdiler reddedilir (HTTP 422):
  - negatif sayı, `injured > affected`, ölçek değeri 0-5 dışında,
    ondalıklı veya metin değer.
- Sınırlar üstündeki sayılar (A ve K) normalizasyonda 100'de durur.

## Örnekler

| affected | injured | urgency | infra | spread | A | K | Y | I | P | Sınıf |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | Low |
| 100000 | 10000 | 5 | 5 | 5 | 100 | 100 | 100 | 100 | 100 | High |
| 50000 | 0 | 0 | 0 | 0 | 50 | 0 | 0 | 0 | 18 | Low |
| 0 | 0 | 5 | 0 | 0 | 0 | 50 | 0 | 0 | 15 | Low |
| 0 | 0 | 5 | 5 | 0 | 0 | 50 | 100 | 0 | 40 | Low |
| 0 | 0 | 5 | 5 | 5 | 0 | 50 | 100 | 100 | 50 | Medium |
| 100000 | 0 | 5 | 5 | 5 | 100 | 50 | 100 | 100 | 85 | High |

## Veri ve API etkisi

- `Priorities` tablosundaki `level` kolonu artık yalnızca `dusuk`, `orta`,
  `yuksek` değerlerini alır. Eski `kritik` kaydı varsa yeni kısıt onu reddeder;
  mevcut kayıtlar silinmedi ve değiştirilmedi.
- `GET /api/v1/dashboard/kpis` içindeki `critical_disasters` alanı Yüksek
  sınıfındaki afetleri sayar.
- `GET/POST /api/v1/disasters/{id}/priority` ve `/priorities` yanıtları aynı
  alanları korur (score, level, factors).

## İki farklı öncelik alanı

Projede iki bağımsız "öncelik" alanı vardır ve bu alanlar **karıştırılmamalıdır**:

| Tablo | Alan | Kabul edilen değerler | İşlev |
|---|---|---|---|
| `priorities` | `level` | `dusuk`, `orta`, `yuksek` | AFETT-39 öncelik sınıflandırması (P formülü sonucu). `kritik` **kabul edilmez**. |
| `aid_requests` | `priority` | `dusuk`, `orta`, `yuksek`, `kritik` | Yardım talebinin kendi aciliyet önceliği. `kritik` değerini **kabul eder**. |

`priorities.level` yalnızca `scoring.level()` üzerinden doldurulur ve bu fonksiyon
asla `'kritik'` döndürmez. `aid_requests.priority` kullanıcı tarafından seçilen
bir yardım talebi aciliyettir ve `ck_aid_priority` kısıtıyla `'kritik'` dahil
dört değeri kabul eder. Mevcut kayıtlar silinmez veya otomatik dönüştürülmez.
