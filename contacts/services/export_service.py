import datetime
from typing import Optional, Tuple, Literal

from contacts.services.bitrix import BitrixClient
from contacts.services.exporters.exporter_factory import get_exporter


class ExportService:
    """
    Сервис экспорта: получает данные из Bitrix
    строит строки и делегирует форматирование конкретному экспортёру.
    """

    def __init__(self, bx: BitrixClient):
        self.bx = bx

    def run_export(
            self,
            fmt: Literal['csv', 'xlsx'],
            created_from: Optional[datetime] = None,
            created_to: Optional[datetime] = None,
    ) -> Tuple[bytes, str, str]:
        contacts = self.bx.get_contacts(created_from, created_to)
        companies_ids = self.bx.get_companies_by_id()
        exporter = get_exporter(fmt)
        rows = exporter.build_contact_rows(contacts, companies_ids)
        return exporter.export(rows)
