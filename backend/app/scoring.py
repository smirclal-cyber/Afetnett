"""AFETT-40/41. Eğitim amaçlı örnek karar desteği."""

from typing import Annotated

from pydantic import Field, model_validator

from app.api.backend import Input

Count = Annotated[int, Field(strict=True, ge=0, le=2_000_000_000)]
Scale = Annotated[int, Field(strict=True, ge=0, le=5)]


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


def score(f: Factors) -> int:
    return (
        min(f.affected, 1000) * 25
        + min(f.injured, 100) * 250
        + 5000 * f.urgency
        + 3000 * f.infrastructure
        + 2000 * f.spread
        + 500
    ) // 1000


def level(value: int) -> str:
    if type(value) is not int or not 0 <= value <= 100:
        raise ValueError("Puan 0–100 arasında olmalı")
    if value >= 75:
        return "kritik"
    if value >= 50:
        return "yuksek"
    if value >= 25:
        return "orta"
    return "dusuk"
