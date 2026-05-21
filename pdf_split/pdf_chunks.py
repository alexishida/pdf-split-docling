from __future__ import annotations

import io
from collections.abc import Callable
from pathlib import Path

from pypdf import PdfReader, PdfWriter


class PdfChunkSizer:
    def __init__(self, reader: PdfReader) -> None:
        self.reader = reader
        self._size_cache: dict[tuple[int, int], int] = {}

    def estimate(self, start_page: int, end_page: int) -> int:
        cache_key = (start_page, end_page)
        cached_size = self._size_cache.get(cache_key)
        if cached_size is not None:
            return cached_size

        buffer = io.BytesIO()
        writer = self._build_writer(start_page, end_page)
        writer.write(buffer)
        size = buffer.tell()
        self._size_cache[cache_key] = size
        return size

    def write(self, start_page: int, end_page: int, destination: Path) -> int:
        writer = self._build_writer(start_page, end_page)
        with destination.open("wb") as output_file:
            writer.write(output_file)
        return destination.stat().st_size

    def _build_writer(self, start_page: int, end_page: int) -> PdfWriter:
        writer = PdfWriter()
        for page_number in range(start_page, end_page):
            writer.add_page(self.reader.pages[page_number])
        return writer


class PdfChunkPlanner:
    def __init__(self, sizer: PdfChunkSizer, limit_bytes: int) -> None:
        self.sizer = sizer
        self.limit_bytes = limit_bytes

    def find_end(
        self,
        start_page: int,
        total_pages: int,
        progress_callback: Callable[[int], None] | None = None,
    ) -> tuple[int, int]:
        """Retorna o maior intervalo contiguo [start_page, end_page) dentro do limite."""
        low = start_page + 1
        low_size = self.sizer.estimate(start_page, low)
        self._report_progress(progress_callback, low)
        if low_size > self.limit_bytes:
            return low, low_size

        high = low
        step = 1
        while high < total_pages:
            candidate_end = min(total_pages, start_page + step + 1)
            candidate_size = self.sizer.estimate(start_page, candidate_end)
            self._report_progress(progress_callback, candidate_end)
            if candidate_size <= self.limit_bytes:
                low = candidate_end
                low_size = candidate_size
                high = candidate_end
                step *= 2
                continue

            high = candidate_end
            break
        else:
            return low, low_size

        left = low + 1
        right = high - 1
        best_end = low
        best_size = low_size

        while left <= right:
            middle = (left + right) // 2
            middle_size = self.sizer.estimate(start_page, middle)
            self._report_progress(progress_callback, middle)
            if middle_size <= self.limit_bytes:
                best_end = middle
                best_size = middle_size
                left = middle + 1
            else:
                right = middle - 1

        return best_end, best_size

    @staticmethod
    def _report_progress(progress_callback: Callable[[int], None] | None, candidate_end: int) -> None:
        if progress_callback is not None:
            progress_callback(candidate_end)
