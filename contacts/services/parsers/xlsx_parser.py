from typing import BinaryIO, Iterable

import openpyxl

from contacts.services.dto import ContactDTO
from contacts.services.parsers.base_parser import BaseParser


class XlsxParser(BaseParser):
    def parse(self, stream: BinaryIO) -> Iterable[ContactDTO]:
        wb = openpyxl.load_workbook(stream)
        ws = wb.active

        rows = ws.iter_rows(values_only=True)

        def row_iter():
            for row in rows:
                yield [(str(c).strip() if c is not None else "") for c in row]

        yield from self._rows_to_contacts(row_iter())
