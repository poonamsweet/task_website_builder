
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from .models import PermissionUserRole
import re
from django.urls import resolve
from django.http import HttpResponseForbidden

class RolePermissionMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user

        if user.is_authenticated and hasattr(user, 'role'):
            path = request.path
            method = request.method

            normalized_path = self.normalize_path(path)

            allowed = PermissionUserRole.objects.filter(
                role=user.role,
                api_endpoint=normalized_path,
                method=method
            ).exists()

            if not allowed and not path.startswith('/admin') and not path.startswith('/static'):
                return HttpResponseForbidden("403 Forbidden: Access Denied")

        return self.get_response(request)

    def normalize_path(self, path):
        patterns = [
            (r"^/websites/[^/]+/$", "/websites/<id>/"),
            (r"^/websites/[^/]+/delete/$", "/websites/<id>/delete/"),
            (r"^/preview/[^/]+/$", "/preview/<id>/"),
        ]
        for pattern, replacement in patterns:
            if re.match(pattern, path):
                return replacement
        return path
