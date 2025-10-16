import csv
from typing import BinaryIO, Iterable

from contacts.services.parsers.base_parser import BaseParser
from contacts.services.dto import ContactDTO


class CsvParser(BaseParser):
    def parse(self, stream: BinaryIO) -> Iterable[ContactDTO]:
        text_iter = (line.decode("utf-8", errors="ignore") for line in stream)
        reader = csv.reader(text_iter, delimiter=",")

        def row_iter():
            for row in reader:
                yield row

        yield from self._rows_to_contacts(row_iter())