from datetime import datetime
from typing import Optional, Dict, Any, Iterable, Tuple, List

from integration_utils.bitrix24.bitrix_token import BitrixToken


class BitrixClient:
    """Сервис для взаимодействия с Bitrix"""

    def __init__(self, token: BitrixToken):
        self.token = token
        self._companies_by_title: Dict[str, str] = {}
        self._companies_by_id: Dict[str, str] = {}
        self._contacts_list: List[Dict[str, str]] = []

    def preload_companies(self) -> None:
        """Предзагружаем компании по запросу к API"""
        companies = self.token.call_list_method("crm.company.list", {"select": ["ID", "TITLE"]})
        self._companies_by_title = {c["TITLE"].strip().lower(): c["ID"] for c in companies if c.get("TITLE")}
        self._companies_by_id = {c["ID"]: c["TITLE"].strip().lower() for c in companies if c.get("ID")}

    def preload_contacts(self) -> None:
        """Предзагружаем контакты по запросу к API"""
        contacts = self.token.call_list_method("crm.contact.list",
                                               {"select": ["ID", "NAME", "LAST_NAME", "PHONE", "EMAIL", "COMPANY_ID"]})
        self._contacts_list = contacts

    def get_contacts(self, start_date: Optional[datetime.date], end_date: Optional[datetime.date]) -> List[
        Dict[str, str]]:
        """
        Получаем список контактов по фильтрам
        от start_date до end_date, если они указаны
        """
        if not start_date and not end_date:
            if not self._contacts_list:
                self.preload_contacts()
            return self._contacts_list
        _filter = {}
        if start_date:
            _filter[">DATE_CREATE"] = start_date.isoformat()
        if end_date:
            _filter["<DATE_CREATE"] = end_date.isoformat()
        return self.token.call_list_method("crm.contact.list",
                                           {"select": ["ID", "NAME", "LAST_NAME", "PHONE", "EMAIL", "COMPANY_ID", ],
                                            "filter": _filter})

    def get_contact_from_all(self, first_name: str, last_name: str) -> Dict[str, Any] | None:
        """Получаем словарь с информацией о контакте по фамилии и имени, если он существует"""
        contacts = self.get_contacts(None, None)
        contact = (next((contact for contact in contacts if
                         contact.get("NAME") == first_name and contact.get("LAST_NAME") == last_name), None))
        if not contact:
            return None
        company_name = self.get_company_title(contact.get("COMPANY_ID"))
        contact["COMPANY_TITLE"] = company_name
        return contact

    def get_companies_by_id(self):
        if not self._companies_by_id:
            self.preload_companies()
        return self._companies_by_id

    def get_company_id(self, title: Optional[str]) -> Optional[str]:
        if not self._companies_by_title:
            self.preload_companies()

        if not title:
            return None
        return self._companies_by_title.get(title.strip().lower())

    def get_company_title(self, company_id: Optional[str]) -> Optional[str]:
        if not self._companies_by_id:
            self.preload_companies()

        if not company_id:
            return None
        return self._companies_by_id.get(company_id)

    def _ensure_companies_by_titles(self, titles: Iterable[str]) -> None:
        """
        Создает недостающие компании батчами и обновить кэш.
        """
        if not self._companies_by_title:
            self.preload_companies()

        to_create: List[str] = []

        seen = set()
        for title in titles:
            if title in seen:
                continue
            seen.add(title)
            if title not in self._companies_by_title:
                to_create.append(title.strip())
        commands = [
            ("crm.company.add", {"fields": {"TITLE": title}}) for title in to_create
        ]
        if not commands:
            return
        self.token.batch_api_call(commands)
        self.preload_companies()

    def run_lists_as_batch_with_company_linking(
            self,
            *,
            new_companies_from_contacts: Iterable[str],
            new_contacts: List[Dict[str, Any]],
            update_contacts: List[Dict[str, Any]],
    ) -> None:
        """
        1) Делает названия компаний уникальными и создаёт их заранее.
        2) Проставляет COMPANY_ID контактам (по названию).
        3) Отправляем в метод batch запрос на создание/обновление контактов.
        """
        self._ensure_companies_by_titles(new_companies_from_contacts)

        def attach_company_id(fields: Dict[str, Any]) -> bool:
            """
            Проставляем COMPANY_ID там, где отсутствует (по заголовку)
            Возвращает True если удалось проставить и False в обратном случае
            """
            if fields.get("COMPANY_ID"):
                return True
            title = fields.get("COMPANY_TITLE")
            if not title:
                return False
            company_id = self.get_company_id(title)
            if not company_id:
                return False
            fields["COMPANY_ID"] = company_id
            fields.pop("COMPANY_TITLE", None)
            return True

        filtered_new_contacts: List[Dict[str, Any]] = []
        for contact in new_contacts:
            if attach_company_id(contact):
                filtered_new_contacts.append(contact)

        filtered_update_contacts: List[Tuple[str, Dict[str, Any]]] = []
        for contact in update_contacts:
            contact_id = contact.get("ID")
            if not contact_id:
                continue
            if not attach_company_id(contact):
                continue
            fields_wo_id = {k: v for k, v in contact.items() if k != "ID"}
            filtered_update_contacts.append((str(contact_id), fields_wo_id))

        create_cmds = [
            ("crm.contact.add", {"fields": f}) for f in filtered_new_contacts
        ]

        update_cmds = [
            ("crm.contact.update", {"id": cid, "fields": f})
            for cid, f in filtered_update_contacts
        ]
        self.token.batch_api_call(update_cmds + create_cmds)
