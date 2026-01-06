from django.conf import settings

class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        port = int(request.get_port())
        tenant = settings.PORT_TENANT_MAP.get(port)

        if not tenant:
            raise Exception('Invalid tenant port')

        request.tenant_db = tenant
        return self.get_response(request)
