from typing import BinaryIO, Iterable

from contacts.services.dto import ContactDTO
from contacts.services.parsers.base_parser import BaseParser
from contacts.services.parsers.csv_parser import CsvParser
from contacts.services.parsers.xlsx_parser import XlsxParser

PARSERS: dict[str, type[BaseParser]] = {
    "csv": CsvParser,
    "xlsx": XlsxParser,
}


def parse_contacts(file_format: str, stream: BinaryIO, **kwargs) -> Iterable[ContactDTO]:
    fmt = (file_format or "").lower()
    parser_cls = PARSERS.get(fmt)
    if not parser_cls:
        raise ValueError(f"Недоступный формат: {file_format}")
    return parser_cls(**kwargs).parse(stream)
