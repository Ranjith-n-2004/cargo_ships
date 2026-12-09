from rest_framework.views import exception_handler

def handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        if isinstance(response.data, dict) and 'detail' not in response.data:
            response.data = {'detail': 'Validation failed.', 'errors': response.data}
    return response
