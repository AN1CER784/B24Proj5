import abc
from typing import BinaryIO, Iterable, Any, List

from contacts.services.dto import ContactDTO

RUS_HEADERS = {
    "имя": "first_name",
    "фамилия": "last_name",
    "номер телефона": "phone",
    "телефон": "phone",
    "почта": "email",
    "e-mail": "email",
    "email": "email",
    "компания": "company_name",
}
DEFAULT_ORDER = ["first_name", "last_name", "phone", "email", "company_name"]


class BaseParser(abc.ABC):
    """
    Базовый интерфейс парсера.
    """

    def __init__(self, has_header: bool = True):
        self.has_header = has_header

    @abc.abstractmethod
    def parse(self, stream: BinaryIO) -> Iterable[ContactDTO]:
        ...

    @staticmethod
    def _norm_header(h: str) -> str:
        key = (h or "").strip().lower()
        return RUS_HEADERS.get(key, key)

    @staticmethod
    def _coerce_cells(row: Iterable[Any]) -> List[str]:
        return [(str(c).strip() if c is not None else "") for c in row]

    def _rows_to_contacts(self, rows: Iterable[List[str]]) -> Iterable[ContactDTO]:
        """
        Превращает строки в ContactDTO.
        rows: итератор списков строк.
        """
        iterator = iter(rows)
        header_map: List[str] | None = None

        if self.has_header:
            headers = self._coerce_cells(next(iterator, []))
            header_map = [self._norm_header(h) for h in headers] if headers else None

        for cells in iterator:
            cells = self._coerce_cells(cells)
            if not cells or all(not c for c in cells):
                continue

            if header_map:
                data = {header_map[i]: cells[i] for i in range(len(header_map))}
            else:
                data = {DEFAULT_ORDER[i]: cells[i] for i in range(min(len(DEFAULT_ORDER), len(cells)))}
                for k in DEFAULT_ORDER[len(cells):]:
                    data.setdefault(k, "")

            yield ContactDTO(
                first_name=data.get("first_name", ""),
                last_name=data.get("last_name", ""),
                phone=data.get("phone", ""),
                email=data.get("email", ""),
                company_name=data.get("company_name", ""),
            )
