import abc
from typing import Iterable, List, Tuple, Dict, Iterator

HEADERS = ["имя", "фамилия", "номер телефона", "почта", "компания"]


class BaseExporter(abc.ABC):
    """
    Базовый интерфейс экспортёра.
    """

    def __init__(self, filename: str | None = None):
        self.filename = filename

    @abc.abstractmethod
    def export(self, rows: Iterable[List[str]]) -> Tuple[bytes, str, str]:
        ...

    @staticmethod
    def build_contact_rows(contacts: Iterable[dict], companies_by_id: Dict[str, str]) -> Iterator[List[str]]:
        """
        Преобразует объекты Bitrix контактов в строки по схеме импорта.
        На первой строке — заголовки.
        """
        yield HEADERS
        for c in contacts:
            phone = ""
            email = ""
            if c.get("PHONE"):
                phone = (c["PHONE"][0] or {}).get("VALUE", "") or ""
            if c.get("EMAIL"):
                email = (c["EMAIL"][0] or {}).get("VALUE", "") or ""
            company_title = companies_by_id.get(str(c.get("COMPANY_ID") or ""), "")
            yield [
                c.get("NAME", "") or "",
                c.get("LAST_NAME", "") or "",
                phone,
                email,
                company_title,
            ]
