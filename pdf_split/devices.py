from __future__ import annotations

import re


class DoclingDevice:
    VALID_NAMES = {"auto", "cpu", "cuda", "mps", "xpu"}

    @classmethod
    def validate(cls, value: str) -> str:
        device = value.strip().lower()
        if device in cls.VALID_NAMES or re.fullmatch(r"cuda:\d+", device):
            return device
        raise ValueError("Dispositivo invalido para o Docling. Use auto, cpu, cuda, cuda:N, mps ou xpu.")

    @staticmethod
    def describe(device_preference: str) -> str:
        if device_preference == "auto":
            return "deteccao automatica"
        if device_preference == "cpu":
            return "CPU"
        if device_preference == "mps":
            return "MPS"
        if device_preference == "xpu":
            return "XPU"
        return device_preference.upper()
