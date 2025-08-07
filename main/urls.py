from django.urls import path
from .views import *

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', EmailLoginAPIView.as_view(), name='login'),
    path('dashboard/', dashboard, name='dashboard'),
    path('logout/', logout_view, name='logout'),


    #admin role
    path('admin/roles/', role_list, name='role_list'),
    path('admin/roles/create/', create_role, name='role_create'),
    path('admin/roles/<int:role_id>/delete/', role_delete, name='role_delete'),
    path('admin/roles/<int:role_id>/permissions/', permission_assign, name='permission_assign'),
    
    path('admin/dashboard/users/', admin_user_list, name='admin_user_list'),
    path('admin/dashboard/update-role/<int:user_id>/', update_role_form, name='update_role_form'),
    path('admin/dashboard/websites/', admin_website_list, name='admin_website_list'),

]
