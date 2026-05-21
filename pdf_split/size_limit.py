from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from .models import SizeLimit


class SizeLimitParser:
    UNITS = {
        "MB": 1024 * 1024,
        "GB": 1024 * 1024 * 1024,
    }

    @classmethod
    def parse(cls, value: str) -> SizeLimit:
        match = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*(MB|GB)\s*", value, flags=re.IGNORECASE)
        if match is None:
            raise ValueError("Limite invalido. Use valores como 50MB ou 1.5GB.")

        raw_amount, raw_unit = match.groups()
        unit = raw_unit.upper()

        try:
            amount = Decimal(raw_amount.replace(",", "."))
        except InvalidOperation as exc:
            raise ValueError("Limite invalido. Use valores como 50MB ou 1.5GB.") from exc

        if amount <= 0:
            raise ValueError("O limite precisa ser maior que zero.")

        size_bytes = int(amount * cls.UNITS[unit])
        if size_bytes <= 0:
            raise ValueError("O limite precisa ser maior que zero.")

        display_amount = format(amount, "f")
        if "." in display_amount:
            display_amount = display_amount.rstrip("0").rstrip(".")

        return SizeLimit(size_bytes=size_bytes, display=f"{display_amount}{unit}")
