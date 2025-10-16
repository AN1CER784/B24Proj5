from typing import BinaryIO, Iterable, Literal

from contacts.services.bitrix import BitrixClient
from contacts.services.dto import ContactDTO
from contacts.services.fields_mapping import map_to_bitrix_fields, map_to_dto
from contacts.services.parsers.parser_factory import parse_contacts


class ImportService:
    """
    Сервис импорта: делегирует сбор данных конкретному парсеру,
    строим данные для создания объектов в Bitrix, передаем их в сервис Bitrix для создания.
    """

    def __init__(self, bx: BitrixClient):
        self.bx = bx

    def run_import(
            self,
            file_format: Literal['csv', 'xlsx'],
            stream: BinaryIO,
            has_header: bool = True,
    ) -> None:

        contacts: Iterable[ContactDTO] = parse_contacts(
            file_format=file_format,
            stream=stream,
            has_header=has_header,
        )

        def _contact_key(first_name: str | None, last_name: str | None) -> str:
            fn = (first_name or "").strip().lower()
            ln = (last_name or "").strip().lower()
            return f"{fn}|{ln}"

        new_contacts = []
        update_contacts = []
        new_companies = []
        seen = set()
        companies_seen = set()

        for contact in contacts:
            key = _contact_key(contact.first_name, contact.last_name)
            if key in seen:
                continue
            company_id = self.bx.get_company_id(contact.company_name)
            fields = map_to_bitrix_fields(contact, company_id)

            if not company_id:
                cname_norm = contact.company_name.strip().lower()
                if cname_norm not in companies_seen:
                    new_companies.append(contact.company_name)
                    companies_seen.add(cname_norm)

            existing_contact = self.bx.get_contact_from_all(contact.first_name, contact.last_name)

            if existing_contact:
                existing_contact_dto = map_to_dto(existing_contact)
                if self.has_differences(existing_contact_dto, contact):
                    fields['ID'] = existing_contact_dto.id
                    # Проставляем явно id телефона и эмейла, которые будем менять (для их обновления)
                    fields['PHONE'][0]["ID"] = existing_contact['PHONE'][0]["ID"] if existing_contact['PHONE'] else None
                    fields['EMAIL'][0]["ID"] = existing_contact['EMAIL'][0]["ID"] if existing_contact['PHONE'] else None
                    update_contacts.append(fields)
                    seen.add(key)
                else:
                    continue
            else:
                new_contacts.append(fields)
                seen.add(key)
        self.bx.run_lists_as_batch_with_company_linking(
            new_companies_from_contacts=new_companies,
            new_contacts=new_contacts,
            update_contacts=update_contacts,
        )

    @staticmethod
    def has_differences(existing_contact: ContactDTO, update_contact: ContactDTO) -> bool:
        """Определяем присутствие изменений в новом поступившем контакте"""
        for key, value in update_contact.__dict__.items():
            existing_value = getattr(existing_contact, key)
            if value is not None and value != existing_value:
                return True
        return False
