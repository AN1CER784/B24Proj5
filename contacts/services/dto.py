from dataclasses import dataclass


@dataclass(frozen=True)
class ContactDTO:
    """DTO для контакта"""
    first_name: str
    last_name: str
    phone: str
    email: str
    company_name: str
    id: str = ''
