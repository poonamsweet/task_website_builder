from.models import PermissionUserRole
import re


def get_resource_from_path(path):
    """
    Map URL paths to resources for permission checks.
    """
    normalized_path = path.rstrip('/') + '/'

    resource_map = {
        '/website/create/': 'website',
        '/website/list/': 'website',
        '/websites/': 'website',
        '/websites/<id>/': 'website',
        '/users/': 'user',
    }

    if normalized_path in resource_map:
        return resource_map[normalized_path]

    if normalized_path.startswith('/website') or normalized_path.startswith('/websites'):
        return 'website'
    if normalized_path.startswith('/users'):
        return 'user'

    return None



def is_allowed(user, path, method):
    if not user or not hasattr(user, 'role') or not user.role:
        return False

    if user.role.name.lower() == 'admin':
        return True

    resource = get_resource_from_path(path)
    if not resource:
        print(f"[Permission Denied] Path '{path}' not mapped to resource.")
        return False

    has_permission = PermissionUserRole.objects.filter(
        role=user.role,
        resource=resource,
        method=method.upper()
    ).exists()

    print(f"[Permission Check] User: {user.username}, Role: {user.role.name}, Resource: {resource}, Method: {method} ➤ {'✅ Allowed' if has_permission else '❌ Denied'}")

    return has_permission
