from typing import Dict, Any

from contacts.services.dto import ContactDTO


def validate_dto(dto: ContactDTO) -> None:
    """Валидация объекта DTO"""
    if not dto.first_name:
        raise ValueError
    if not dto.last_name:
        raise ValueError
    if not dto.phone:
        raise ValueError
    if not dto.email:
        raise ValueError
    if not dto.company_name:
        raise ValueError


def map_to_bitrix_fields(dto: ContactDTO, cid: str) -> Dict[str, Any]:
    """
    Преобразование DTO в поля для Bitrix.
    """
    validate_dto(dto)

    return {
        "NAME": dto.first_name,
        "LAST_NAME": dto.last_name,
        "PHONE": [{"VALUE": dto.phone}],
        "EMAIL": [{"VALUE": dto.email}],
        "COMPANY_ID": cid,
        "COMPANY_TITLE": dto.company_name,
    }


def map_to_dto(fields: Dict[str, Any]) -> ContactDTO:
    """
    Преобразование полей из Bitrix в DTO.
    """
    return ContactDTO(
        first_name=fields.get("NAME"),
        last_name=fields.get("LAST_NAME"),
        phone=fields.get("PHONE", [{}])[0].get("VALUE"),
        email=fields.get("EMAIL", [{}])[0].get("VALUE"),
        company_name=fields.get("COMPANY_TITLE"),
        id=fields.get("ID"),
    )
