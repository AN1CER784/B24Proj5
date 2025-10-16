import csv
import io
from typing import Iterable, List, Tuple

from .base_exporter import BaseExporter


class CsvExporter(BaseExporter):
    def __init__(self, filename: str | None = None, ):
        super().__init__(filename or "contacts.csv")

    def export(self, rows: Iterable[List[str]]) -> Tuple[bytes, str, str]:
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        for row in rows:
            writer.writerow(row)
        payload = buf.getvalue().encode("utf-8")
        return payload, "text/csv; charset=utf-8", self.filename
