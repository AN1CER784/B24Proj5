from __future__ import annotations

from typing import Dict, Type

from contacts.services.exporters.base_exporter import BaseExporter
from contacts.services.exporters.csv_exporter import CsvExporter
from contacts.services.exporters.xlsx_exporter import XlsxExporter

EXPORTERS: Dict[str, Type[BaseExporter]] = {
    "csv": CsvExporter,
    "xlsx": XlsxExporter,
}


def get_exporter(fmt: str) -> BaseExporter:
    fmt = (fmt or "").lower()
    cls = EXPORTERS.get(fmt)
    if not cls:
        raise ValueError(f"Недоступный формат: {fmt}")
    return cls()
