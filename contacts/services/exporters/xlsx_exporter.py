import io
from typing import Iterable, List, Tuple

from openpyxl import Workbook

from .base_exporter import BaseExporter


class XlsxExporter(BaseExporter):
    def __init__(self, filename: str | None = None):
        super().__init__(filename or "contacts.xlsx")

    def export(self, rows: Iterable[List[str]]) -> Tuple[bytes, str, str]:
        wb = Workbook()
        ws = wb.active
        for row in rows:
            ws.append(row)
        buf = io.BytesIO()
        wb.save(buf)
        payload = buf.getvalue()
        ctype = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        return payload, ctype, self.filename
