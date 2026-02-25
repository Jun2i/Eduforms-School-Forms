from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('forms/', views.form_list, name='form_list'),
    path('forms/<int:pk>/', views.form_detail, name='form_detail'),
    path('forms/<int:pk>/request/', views.request_form, name='request_form'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('requests/<int:pk>/', views.request_detail, name='request_detail'),

    # Authentication (use Student ID based login)
    path('accounts/login/', views.student_login, name='login'),
    path('accounts/logout/', views.logout_view, name='logout'),
    path('accounts/profile/', views.profile_view, name='profile'),
    path('accounts/settings/', views.settings_view, name='settings'),
<<<<<<< HEAD
    path('accounts/password-change/', auth_views.PasswordChangeView.as_view(
        template_name='RequestForms/change_password.html',
        success_url='/accounts/settings/'
    ), name='password_change'),
=======
>>>>>>> c06ad27a4672f35e19d491b909dbda4bac1618ed
    path('accounts/signup/', views.signup, name='signup'),

    # Staff Authentication
    path('staff/signup/', views.staff_signup, name='staff_signup'),
    path('staff/login/', views.staff_login, name='staff_login'),
    
    # Admin Management (using 'dashboard' and 'manage' to avoid conflict with Django admin)
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
<<<<<<< HEAD
    path('staff/profile/', views.admin_profile_view, name='admin_profile'),
=======
>>>>>>> c06ad27a4672f35e19d491b909dbda4bac1618ed
    path('manage/requests/', views.admin_requests, name='admin_requests'),
    path('manage/requests/<int:pk>/accept/', views.accept_request, name='accept_request'),
    path('manage/requests/<int:pk>/reject/', views.reject_request, name='reject_request'),
    path('manage/requests/<int:pk>/process/', views.process_request, name='process_request'),
    path('manage/requests/<int:pk>/complete/', views.complete_request, name='complete_request'),
    path('requests/<int:pk>/receipt/', views.download_receipt, name='download_receipt'),
    path('forms/catalog/', views.download_forms_catalog, name='download_forms_catalog'),
    
    # System Settings & Configuration
    path('admin/settings/', views.admin_system_settings, name='admin_system_settings'),
    path('admin/roles/', views.admin_roles_management, name='admin_roles_management'),
    path('admin/roles/<int:role_id>/edit/', views.admin_role_edit, name='admin_role_edit'),
    path('admin/statuses/', views.admin_request_statuses, name='admin_request_statuses'),
<<<<<<< HEAD

    # 2FA Settings
    path('accounts/setup-2fa/', views.setup_2fa, name='setup_2fa'),
    path('accounts/verify-2fa-setup/', views.verify_2fa_setup, name='verify_2fa_setup'),
    path('accounts/disable-2fa/', views.disable_2fa, name='disable_2fa'),
    path('accounts/verify-2fa-login/', views.verify_2fa_login, name='verify_2fa_login'),
=======
>>>>>>> c06ad27a4672f35e19d491b909dbda4bac1618ed
]
