import json

from django.conf import settings
from django.http import JsonResponse
from django.http.request import UnreadablePostError


MAX_BOOKING_BODY_BYTES = 32 * 1024


def read_json_object(request):
    # Read a size-limited JSON object or return a public error response.
    if request.content_type != 'application/json':
        return JsonResponse({'error': 'expected_json'}, status=400)

    max_bytes = MAX_BOOKING_BODY_BYTES
    if settings.DATA_UPLOAD_MAX_MEMORY_SIZE is not None:
        max_bytes = min(max_bytes, settings.DATA_UPLOAD_MAX_MEMORY_SIZE)

    try:
        body = request.read(max_bytes + 1)
    except UnreadablePostError:
        return JsonResponse({'error': 'invalid_json'}, status=400)

    if len(body) > max_bytes:
        return JsonResponse({'error': 'request_too_large'}, status=413)

    try:
        data = json.loads(body)
    except (ValueError, RecursionError):
        return JsonResponse({'error': 'invalid_json'}, status=400)

    if not isinstance(data, dict):
        return JsonResponse({'error': 'expected_json_object'}, status=400)

    return data


def form_error_codes(form):
    # Reading form.errors runs validation and returns codes without exposing submitted values.
    return {
        field: [error.code for error in errors]
        for field, errors in form.errors.as_data().items()
    }
# VA
