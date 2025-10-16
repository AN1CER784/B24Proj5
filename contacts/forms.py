from datetime import timedelta, datetime

from django import forms
from django.core.validators import FileExtensionValidator

FILE_FORMATS = (("csv", "CSV (.csv)"), ("xlsx", "XLSX (.xlsx)"))


class UploadContactsForm(forms.Form):
    file_format = forms.ChoiceField(choices=FILE_FORMATS, initial="csv", label="Формат файла")
    file = forms.FileField(
        label="Файл",
        validators=[FileExtensionValidator(allowed_extensions=["csv", "xlsx"])],
    )
    has_header = forms.BooleanField(label="Первая строка — заголовки", required=False, initial=True)

    def clean(self):
        cleaned_data = super().clean()
        f = cleaned_data.get("file")
        fmt = (cleaned_data.get("file_format") or "").lower()
        if f:
            ext = f.name.rsplit(".", 1)[-1].lower()
            if ext != fmt:
                self.add_error("file", "Расширение файла не соответствует выбранному формату.")

        if f and getattr(f, "size", 0) > 20 * 1024 * 1024:
            self.add_error("file", "Файл слишком большой (максимум 20 МБ).")
        return cleaned_data


class ExportContactsForm(forms.Form):
    PERIOD_CHOICES = (
        ("all", "За всё время"),
        ("1", "За последние сутки"),
        ("7", "За 7 дней"),
        ("30", "За 30 дней"),
        ("custom", "Произвольный период"),
    )
    created = forms.ChoiceField(choices=PERIOD_CHOICES, initial="all",
                                widget=forms.Select(attrs={"class": "form-select", "id": "createdSelect"}))
    created_from = forms.DateField(required=False,
                                   widget=forms.DateInput(
                                       attrs={"type": "date", "class": "form-control", "id": "fromInput"}))
    created_to = forms.DateField(required=False,
                                 widget=forms.DateInput(
                                     attrs={"type": "date", "class": "form-control", "id": "toInput"}))
    file_format = forms.ChoiceField(choices=FILE_FORMATS, initial="csv", label="Формат файла")

    def clean(self):
        cd = super().clean()
        period = cd.get("created")
        f = cd.get("created_from")
        t = cd.get("created_to")

        if period == "custom":
            if not f or not t:
                raise forms.ValidationError("Укажите обе даты для произвольного периода.")
            if f > t:
                raise forms.ValidationError("Начальная дата не может быть больше конечной.")
            else:
                t += timedelta(days=1)
        else:
            if period in ('1', '7', '30'):
                now = datetime.now()
                cd["created_from"], cd["created_to"] = now - timedelta(days=int(period)), now
            else:
                cd["created_from"] = None
                cd["created_to"] = None
        return cd
