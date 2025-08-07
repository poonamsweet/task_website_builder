from django.shortcuts import render, redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import EmailLoginSerializer, RegisterSerializer, UserRoleUpdateSerializer
from .models import User, Role,PermissionUserRole
from website.models import Website
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.urls import reverse
from django.contrib.auth import login
from .forms import LoginForm, RegisterForm
from django.views import View
from django.utils.decorators import method_decorator
from django.http import HttpResponseForbidden
from. forms import RoleForm, PermissionForm
from django.contrib.auth import logout
from .utils import is_allowed




def role_required(allowed_roles):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if not request.user.role or request.user.role.name not in allowed_roles:
                return HttpResponseForbidden("You do not have permission.")
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


@login_required
def dashboard(request):
    user = request.user
    return render(request, 'admin/dashboard.html', {'user': user})


class RegisterView(View):
    def get(self, request):
        form = RegisterForm()
        return render(request, 'auth/register.html', {'form': form})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')  # or admin_user_list
        return render(request, 'auth/register.html', {'form': form})




class EmailLoginAPIView(APIView):
    def get(self, request):
        form = LoginForm()
        return render(request, 'auth/login.html', {'form': form})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            return redirect('dashboard') 
        return render(request, 'auth/login.html', {'form': form})


@login_required
@role_required(['admin'])
def admin_user_list(request):
    users = User.objects.all()
    roles = Role.objects.all()  # fetch all roles from DB
    return render(request, 'admin/user_list.html', {
        "users": users,
        "roles": roles
    })




@csrf_exempt
@login_required
@role_required(['admin'])
def update_role_form(request, user_id):
    if request.method == "POST":
        role_name = request.POST.get("role")
        print("Selected Role from form:", role_name)

        try:
            role_instance = Role.objects.get(name=role_name)

            user = User.objects.get(id=user_id)
            print("Updating user:", user)

            user.role = role_instance
            user.save()
            print("Role updated successfully.")

        except Role.DoesNotExist:
            print("Role not found in DB:", role_name)

    return redirect(reverse('admin_user_list'))




@login_required
@role_required(['admin', 'editor', 'viewer'])
def admin_website_list(request):
    if request.user.role.name == "admin":
        websites = Website.objects.all()
    elif request.user.role.name == "editor":
        websites = Website.objects.filter(user_id=request.user.id)
    else:  # viewer
        websites = Website.objects.all()  # Or apply restrictions if needed

    return render(request, 'admin/website_list.html', {"websites": websites})






@login_required
def role_list(request):
    if not request.user.role or request.user.role.name != 'admin':
        return redirect('login')

    roles = Role.objects.all()
    return render(request, 'admin/role_permission.html',{'roles': roles})


@login_required
def create_role(request):
    if request.method == 'POST':
        form = RoleForm(request.POST)
        if form.is_valid():
            role = form.save()
            return redirect('permission_assign', role_id=role.id)  # ⬅️ Go to assign permission
    else:
        form = RoleForm()
    return render(request, 'admin/role_form.html', {'form': form})

@login_required
def role_delete(request, role_id):
    if not request.user.role or request.user.role.name != 'admin':
        return redirect('login')

    role = Role.objects.get(id=role_id)
    role.delete()
    return redirect('role_list')


@login_required
def permission_assign(request, role_id):
    if not request.user.role or request.user.role.name != 'admin':
        return redirect('login')

    role = Role.objects.get(id=role_id)
    form = PermissionForm(request.POST or None, initial={'role': role})
    if form.is_valid():
        form.save()
        return redirect('role_list')

    return render(request, 'admin/permission_form.html', {'form': form, 'role': role})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')  