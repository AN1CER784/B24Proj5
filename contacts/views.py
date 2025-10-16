from django.http import HttpResponseBadRequest, HttpResponse
from django.shortcuts import render

from contacts.forms import UploadContactsForm, ExportContactsForm
from contacts.services.bitrix import BitrixClient
from contacts.services.export_service import ExportService
from contacts.services.import_service import ImportService
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth


@main_auth(on_cookies=True)
def contacts_upload(request):
    form = UploadContactsForm()
    if request.method == 'POST':
        form = UploadContactsForm(request.POST, request.FILES)
        if form.is_valid():
            token = request.bitrix_user_token
            bitrix = BitrixClient(token)
            importer = ImportService(bitrix)
            try:
                importer.run_import(
                    file_format=form.cleaned_data['file_format'],
                    stream=form.cleaned_data['file'],
                    has_header=form.cleaned_data['has_header'],
                )
                return render(request, 'contacts/upload.html', {'success': True, 'form': form})
            except ValueError:
                return HttpResponseBadRequest(f"Неверный формат данных")
    return render(request, "contacts/upload.html", {"form": form})


@main_auth(on_cookies=True)
def contacts_export(request):
    form = ExportContactsForm()
    if request.method == 'POST':
        form = ExportContactsForm(request.POST)
        if form.is_valid():
            token = request.bitrix_user_token
            bitrix = BitrixClient(token)
            exporter = ExportService(bitrix)
            created_from = form.cleaned_data['created_from']
            created_to = form.cleaned_data['created_to']

            file, content_type, filename = exporter.run_export(
                fmt=form.cleaned_data['file_format'],
                created_from=created_from,
                created_to=created_to,
            )
            response = HttpResponse(file, content_type=content_type)
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
    return render(request, 'contacts/export.html', {"form": form})
