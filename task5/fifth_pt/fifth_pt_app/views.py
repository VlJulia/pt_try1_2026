import os
from django.conf import settings
from django.http import HttpResponse, Http404, JsonResponse
from django.shortcuts import render
from pathlib import Path
from django.views.decorators.csrf import csrf_exempt
import json
import logging
logger = logging.getLogger('fifth-pt-container')


def get_file(request):
    filename = request.GET.get("file")
    if not filename:
        logger.warning("No file specified in the request")
        raise Http404("File not specified")
    
    file_path = Path(filename)
    if (file_path.suffix == ".txt"):
        file_path = os.path.join(settings.MEDIA_ROOT, 'documents', file_path)
        if os.path.exists(file_path):
            with open(file_path, 'rb') as file:
                response = HttpResponse(file.read(), content_type='text/plain')
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                logger.info(f"File {filename} succsessfully downloaded")
                return response
        logger.warning(f"File not found: {filename}")
    else:
        logger.warning(f"Unsupported file type requested: {filename}")

    raise Http404("File not found or unsupported file type")


def home(request):
    user_type = request.GET.get('user_type', 'employee')

    if user_type == 'employee':
        files = [
            "lease_agreement", "acceptance_certificate", "technical_passport",
            "financial_report", "invoice", "payment_details",
            "service_application", "document_package", "reporting"
        ]
    else:
        files = [
            "lease_agreement", "invoice",
            "service_application", "document_package"
        ]
    
    return render(request, "task5.html", {
        "files": files,
        "user_type": user_type
    })


@csrf_exempt
def send_document(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            response_data = {
                "success": True,
                "message": "Документ успешно отправлен",
                "document_id": f"DOC-{os.urandom(4).hex().upper()}",
                "timestamp": "2024-01-15 10:30:00"
            }
            return JsonResponse(response_data)
        except Exception as e:
            return JsonResponse({
                "success": False,
                "message": f"Ошибка при отправке: {str(e)}"
            }, status=400)
    
    return JsonResponse({
        "success": False,
        "message": "Метод не поддерживается"
    }, status=405)


def get_document_categories(request):
    """API для получения категорий документов"""
    categories = [
        {
            "id": "real_estate",
            "name": "Документы по недвижимости",
            "documents": [
                {"id": "lease_agreement", "name": "Договор аренды"},
                {"id": "acceptance_certificate", "name": "Акт приёма-передачи"},
                {"id": "technical_passport", "name": "Технический паспорт"}
            ]
        },
        {
            "id": "finance",
            "name": "Финансовые документы",
            "documents": [
                {"id": "financial_report", "name": "Финансовый отчёт"},
                {"id": "invoice", "name": "Счёт-фактура"},
                {"id": "payment_details", "name": "Платёжные реквизиты"}
            ]
        },
        {
            "id": "send",
            "name": "Отправка документов",
            "documents": [
                {"id": "service_application", "name": "Заявление на услугу"},
                {"id": "document_package", "name": "Комплект документов"},
                {"id": "reporting", "name": "Отчётность"}
            ]
        }
    ]
    return JsonResponse({"categories": categories})