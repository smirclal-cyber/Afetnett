"""AFETT-39/40/41. Öncelik puanı ve sınıflandırma (eğitim amaçlı karar desteği).

Formül (Jira AFETT-39): P = 0.35A + 0.30K + 0.25Y + 0.10I

A: etkilenen kişi sayısı, K: yaralı ve acil ihtiyaç, Y: altyapı hasarı,
I: etki/yayılım alanı. Her faktör önce 0-100 aralığına normalize edilir.
"""

import math
from typing import Annotated

from pydantic import Field, model_validator

from app.api.backend import Input

Count = Annotated[int, Field(strict=True, ge=0, le=2_000_000_000)]
Scale = Annotated[int, Field(strict=True, ge=0, le=5)]

# Tek kaynak: ağırlıklar, eşikler ve normalizasyon üst sınırları.
# Değiştirilecekse yalnızca burası değiştirilir; belge: documentation/ONCELIKLENDIRME.md
WEIGHT_AFFECTED = 0.35
WEIGHT_INJURED = 0.30
WEIGHT_INFRASTRUCTURE = 0.25
WEIGHT_SPREAD = 0.10
WEIGHTS = (WEIGHT_AFFECTED, WEIGHT_INJURED, WEIGHT_INFRASTRUCTURE, WEIGHT_SPREAD)

HIGH_THRESHOLD = 75.0
MEDIUM_THRESHOLD = 50.0

# Klinik ölçek: 0-5 değerleri doğrusal olarak 0-100'e taşınır (5 -> 100).
SCALE_CAP = 5

# Sayısal kısım: üst sınırda tam 100 puan. Varsayılan referans değerleri.
AFFECTED_CAP = 100_000
INJURED_CAP = 10_000


def normalize(value: float, cap: float) -> float:
    """Değeri 0-100 aralığına taşır; cap üzerindeki değerler 100'de durur."""
    if not cap > 0:
        raise ValueError("Normalizasyon üst sınırı pozitif olmalı")
    if not 0 <= value <= cap:
        raise ValueError(f"Değer 0 ile {cap:g} arasında olmalı: {value!r}")
    return 100.0 * value / cap


def validate_weights(weights=WEIGHTS) -> None:
    """Ağırlıklar negatif olamaz ve toplamı 1.0 olmalı (kayan nokta payı ile)."""
    if any(not isinstance(w, (int, float)) or not 0 <= w <= 1 for w in weights):
        raise ValueError("Her ağırlık 0 ile 1 arasında olmalı")
    if not math.isclose(sum(weights), 1.0, abs_tol=1e-9):
        raise ValueError(f"Ağırlık toplamı 1.0 olmalı: {sum(weights)!r}")


# Uygulama başlangıcında (modül içe aktarılırken) doğrulanır; yanlışsa açılmaz.
validate_weights()


class Factors(Input):
    affected: Count
    injured: Count
    urgency: Scale
    infrastructure: Scale
    spread: Scale

    @model_validator(mode="after")
    def check_counts(self):
        if self.injured > self.affected:
            raise ValueError("Yaralı sayısı etkilenen kişi sayısını aşamaz")
        return self


def components(f: Factors) -> dict[str, float]:
    """Her faktörün 0-100 normalize edilmiş değeri."""
    return dict(
        affected=normalize(min(f.affected, AFFECTED_CAP), AFFECTED_CAP),
        injured=normalize(min(f.injured, INJURED_CAP), INJURED_CAP),
        urgency=normalize(f.urgency, SCALE_CAP),
        infrastructure=normalize(f.infrastructure, SCALE_CAP),
        spread=normalize(f.spread, SCALE_CAP),
    )


def score(f: Factors) -> int:
    """0-100 tam sayı puan. K faktörü yaralı ve acil ihtiyaç ortalamasıdır."""
    c = components(f)
    injured_and_urgency = (c["injured"] + c["urgency"]) / 2
    total = (
        WEIGHT_AFFECTED * c["affected"]
        + WEIGHT_INJURED * injured_and_urgency
        + WEIGHT_INFRASTRUCTURE * c["infrastructure"]
        + WEIGHT_SPREAD * c["spread"]
    )
    return round(min(max(total, 0.0), 100.0))


def level(value: int) -> str:
    """AFETT-39 eşikleri: High 75-100, Medium 50-74.99, Low 0-49.99."""
    if type(value) is not int or not 0 <= value <= 100:
        raise ValueError("Puan 0-100 arasında tam sayı olmalı")
    if value >= HIGH_THRESHOLD:
        return "yuksek"
    if value >= MEDIUM_THRESHOLD:
        return "orta"
    return "dusuk"
