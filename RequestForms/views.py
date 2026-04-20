from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.views import PasswordResetView, PasswordResetConfirmView
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login, authenticate
from django.contrib.auth.models import User
from .models import (Form, FormRequest, StudentProfile, SystemSettings, Role, 
                     UserRoleAssignment, NotificationSettings)
from .forms import (FormRequestForm, SignUpForm, StudentProfileUpdateForm, StaffSignUpForm,
                    SystemSettingsForm, RoleForm, NotificationSettingsForm, CustomPasswordResetForm)
import pyotp
import qrcode
import base64
from .utils import (generate_request_receipt, 
                     send_request_confirmation_email, send_request_approval_email, 
                     send_request_rejection_email, send_registration_email)
from io import BytesIO

def staff_signup(request):
    """Registration for administrative staff"""
    if request.method == 'POST':
        form = StaffSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            try:
                send_registration_email(user)
            except Exception as e:
                import logging
                logging.getLogger(__name__).error(f"Email error: {e}")
            auth_login(request, user)
            messages.success(request, 'Staff account created successfully.')
            return redirect('home')
    else:
        form = StaffSignUpForm()
    return render(request, 'RequestForms/staff_signup.html', {'form': form})


# LEGACY staff_login removed in favor of unified_login

def home(request):
    """Public home page"""
    if request.user.is_authenticated:
        return redirect('student_dashboard')
    
    forms = Form.objects.filter(is_active=True)[:6]
    context = {
        'featured_forms': forms,
        'total_forms': Form.objects.filter(is_active=True).count(),
        'total_requests': FormRequest.objects.count(),
    }
    return render(request, 'RequestForms/home_public.html', context)

@login_required(login_url='login')
def student_dashboard(request):
    """Student dashboard showing personalized content"""
    forms = Form.objects.filter(is_active=True)[:6]
    
    # Calendar Events
    calendar_events = []
    
    if request.user.is_staff:
        user_requests = FormRequest.objects.exclude(status='rejected').select_related('student', 'form')
        total_requests_count = FormRequest.objects.count()
    else:
        user_requests = FormRequest.objects.filter(student=request.user).exclude(status='rejected').select_related('form')
        total_requests_count = FormRequest.objects.filter(student=request.user).count()
    
    for req in user_requests:
        status_display = "Released" if req.status == 'completed' else req.get_status_display()

        
        # Determine event date based on status
        if req.status == 'completed':
            date_val = req.completed_at.date() if req.completed_at else req.expected_release_date
            bg_color = '#2ecc71' # Green
        elif req.status in ['approved', 'processing']:
            date_val = req.expected_release_date
            bg_color = '#3498db' # Blue
        else: # pending
            date_val = req.requested_at.date()
            bg_color = '#f1c40f' # Yellow
            
        event_title = f"{req.form.name} ({status_display})"
        if request.user.is_staff:
            student_name = req.student.get_full_name() or req.student.username
            event_title = f"{req.form.name} - {student_name} ({status_display})"
            
        calendar_events.append({
            'title': event_title,
            'start': date_val.strftime('%Y-%m-%d') if date_val else req.requested_at.strftime('%Y-%m-%d'),
            'url': f"/requests/{req.pk}/",
            'backgroundColor': bg_color,
            'borderColor': bg_color,
            'extendedProps': {
                'formName': req.form.name,
                'requestDate': req.requested_at.strftime('%B %d, %Y'),
                'acceptedDate': req.approved_at.strftime('%B %d, %Y') if req.approved_at else 'N/A',
                'releaseDate': req.expected_release_date.strftime('%B %d, %Y') if req.expected_release_date else 'N/A',
                'status': status_display,
                'requestee': req.student.get_full_name() or req.student.username
            }
        })
            
    import json
    context = {
        'featured_forms': forms,
        'total_forms': Form.objects.filter(is_active=True).count(),
        'total_requests': total_requests_count,
        'calendar_events': json.dumps(calendar_events),
    }
    return render(request, 'RequestForms/home.html', context)


@login_required(login_url='login')
def profile_view(request):
    """User profile management with profile picture upload"""
    import json
    from django.http import JsonResponse
    from django.core.files.storage import default_storage
    
    student_profile, created = StudentProfile.objects.get_or_create(user=request.user)
    
    # Handle AJAX profile picture upload
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # Handle profile picture delete request
        if request.POST.get('delete_profile_picture'):
            if student_profile.profile_picture:
                # Delete the old file
                try:
                    if default_storage.exists(student_profile.profile_picture.name):
                        default_storage.delete(student_profile.profile_picture.name)
                except Exception as e:
                    print(f"Error deleting file: {e}")
                
                # Clear the database reference
                student_profile.profile_picture.delete(save=False)
                student_profile.save()
            return JsonResponse({'success': True, 'message': 'Profile picture removed'})
        
        # Handle profile picture upload via AJAX
        if 'profile_picture' in request.FILES:
            profile_picture = request.FILES['profile_picture']
            
            # Validate file
            max_size = 2 * 1024 * 1024  # 2MB
            allowed_types = ['image/jpeg', 'image/png']
            allowed_extensions = ['.jpg', '.jpeg', '.png']
            
            # Check file size
            if profile_picture.size > max_size:
                return JsonResponse({
                    'success': False,
                    'error': f'File size exceeds {max_size // (1024*1024)}MB limit'
                }, status=400)
            
            # Check file type
            if profile_picture.content_type not in allowed_types:
                return JsonResponse({
                    'success': False,
                    'error': 'Only JPEG and PNG images are allowed'
                }, status=400)
            
            # Check file extension
            import os
            file_ext = os.path.splitext(profile_picture.name)[1].lower()
            if file_ext not in allowed_extensions:
                return JsonResponse({
                    'success': False,
                    'error': f'Invalid file extension. Allowed: {", ".join(allowed_extensions)}'
                }, status=400)
            
            # Delete old profile picture if exists
            if student_profile.profile_picture:
                try:
                    if default_storage.exists(student_profile.profile_picture.name):
                        default_storage.delete(student_profile.profile_picture.name)
                except Exception as e:
                    print(f"Error deleting old file: {e}")
            
            # Save the new profile picture
            try:
                student_profile.profile_picture = profile_picture
                student_profile.save()
                
                return JsonResponse({
                    'success': True,
                    'message': 'Profile picture updated successfully',
                    'image_url': student_profile.profile_picture.url,
                    'student_name': f"{request.user.first_name} {request.user.last_name}",
                    'student_id': student_profile.roll_number or request.user.username
                })
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'error': f'Failed to save profile picture: {str(e)}'
                }, status=500)
        
        # Handle general profile update via AJAX
        student_profile_form = StudentProfileUpdateForm(request.POST, request.FILES, instance=student_profile)
        if student_profile_form.is_valid():
            # Save student profile info
            student_profile_form.save()
            
            # Update User fields
            first = request.POST.get('first_name', '').strip()
            last = request.POST.get('last_name', '').strip()
            email = request.POST.get('email', '').strip()
            
            user = request.user
            user_updated = False
            if first and first != user.first_name:
                user.first_name = first
                user_updated = True
            if last and last != user.last_name:
                user.last_name = last
                user_updated = True
            if email and email != user.email:
                user.email = email
                user_updated = True
            
            if user_updated:
                user.save()

            return JsonResponse({
                'success': True,
                'message': 'Profile updated successfully'
            })
        else:
            return JsonResponse({
                'success': False,
                'error': student_profile_form.errors.as_text()
            }, status=400)
    
    # Handle regular form submission (non-AJAX)
    if request.method == 'POST':
        form = StudentProfileUpdateForm(request.POST, request.FILES, instance=student_profile)
        if form.is_valid():
            # Save all profile fields (form handles all fields including profile_picture)
            form.save()

            # Update User fields that are edited in the template
            first = request.POST.get('first_name', '').strip()
            last = request.POST.get('last_name', '').strip()
            email = request.POST.get('email', '').strip()
            
            user = request.user
            if first:
                user.first_name = first
            if last:
                user.last_name = last
            if email:
                user.email = email
            user.save()

            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
        else:
            # Show form errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = StudentProfileUpdateForm(instance=student_profile)
    
    context = {
        'student_profile': student_profile,
        'form': form,
        'user': request.user,
    }
    return render(request, 'RequestForms/profile_new.html', context)


@login_required(login_url='login')
def settings_view(request):
    """User account settings and notification preferences"""
    user = request.user
    
    # Get or create notification settings for the user
    notification_settings, created = NotificationSettings.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        form = NotificationSettingsForm(request.POST, instance=notification_settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your notification settings have been updated successfully!')
            return redirect('settings')
    else:
        form = NotificationSettingsForm(instance=notification_settings)
    
    context = {
        'notification_form': form,
        'notification_settings': notification_settings,
    }
    return render(request, 'RequestForms/settings.html', context)


def check_admin_permission(user):
    """Check if user has admin access"""
    if not user.is_authenticated or not user.is_staff:
        return False
    try:
        role_assignment = UserRoleAssignment.objects.get(user=user)
        return role_assignment.role.role in ['admin', 'registrar']
    except UserRoleAssignment.DoesNotExist:
        return user.is_superuser


@login_required(login_url='login')
def admin_system_settings(request):
    """Admin settings for system configuration"""
    if not check_admin_permission(request.user):
        messages.error(request, 'You do not have permission to access admin settings.')
        return redirect('home')
    
    settings = SystemSettings.get_settings()
    
    if request.method == 'POST':
        form = SystemSettingsForm(request.POST, request.FILES, instance=settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'System settings have been updated successfully!')
            return redirect('admin_system_settings')
    else:
        form = SystemSettingsForm(instance=settings)
    
    context = {
        'form': form,
        'settings': settings,
        'form_title': 'System Settings',
        'section': 'General Settings'
    }
    return render(request, 'RequestForms/admin_settings.html', context)


@login_required(login_url='login')
def admin_roles_management(request):
    """Admin panel for managing user roles and permissions"""
    if not check_admin_permission(request.user):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')
    
    roles = Role.objects.all()
    
    context = {
        'roles': roles,
        'section': 'User Roles',
        'page_title': 'User Roles & Permissions Management'
    }
    return render(request, 'RequestForms/admin_roles.html', context)


@login_required(login_url='login')
def admin_role_edit(request, role_id):
    """Edit a specific role's permissions"""
    if not check_admin_permission(request.user):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')
    
    role = get_object_or_404(Role, pk=role_id)
    
    if request.method == 'POST':
        form = RoleForm(request.POST, instance=role)
        if form.is_valid():
            form.save()
            messages.success(request, f'Role "{role.get_role_display()}" has been updated successfully!')
            return redirect('admin_roles_management')
    else:
        form = RoleForm(instance=role)
    
    context = {
        'form': form,
        'role': role,
        'section': 'User Roles',
    }
    return render(request, 'RequestForms/admin_role_edit.html', context)


@login_required(login_url='login')
def admin_request_statuses(request):
    """Admin panel for managing request statuses"""
    if not check_admin_permission(request.user):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')
    
    from .models import RequestStatus
    
    statuses = RequestStatus.objects.all()
    
    context = {
        'statuses': statuses,
        'section': 'Request Management',
        'page_title': 'Request Status Configuration'
    }
    return render(request, 'RequestForms/admin_statuses.html', context)


def form_list(request):
    """Display all available forms with filtering"""
    forms = Form.objects.filter(is_active=True)
    category = request.GET.get('category')
    search = request.GET.get('search')
    
    if category:
        forms = forms.filter(category=category)
    if search:
        forms = forms.filter(name__icontains=search) | forms.filter(description__icontains=search)
    
    categories = Form.FORM_CATEGORIES
    
    # Get system settings for logo
    system_settings = SystemSettings.get_settings()
    
    context = {
        'forms': forms,
        'categories': categories,
        'selected_category': category,
        'search_query': search,
        'system_settings': system_settings,
    }
    return render(request, 'RequestForms/form_list.html', context)


def form_detail(request, pk):
    """View details of a specific form"""
    form = get_object_or_404(Form, pk=pk)
    # Allow multiple requests - don't check if user has already requested
    user_has_requested = False
    
    context = {
        'form': form,
        'user_has_requested': user_has_requested,
    }
    return render(request, 'RequestForms/form_detail.html', context)


@login_required(login_url='login')
def request_form(request, pk):
    """Handle form request submission"""
    form = get_object_or_404(Form, pk=pk)
    
    # Check if user already requested this form - ALLOW MULTIPLE
    # existing_request = FormRequest.objects.filter(form=form, student=request.user).first()
    # if existing_request:
    #     messages.warning(request, 'You have already requested this form.')
    #     return redirect('form_detail', pk=pk)
    
    # Get or create student profile
    student_profile, created = StudentProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form_request_form = FormRequestForm(request.POST)
        student_profile_form = StudentProfileUpdateForm(request.POST, request.FILES, instance=student_profile)
        
        if form_request_form.is_valid() and student_profile_form.is_valid():
            # Save student profile info first
            profile = student_profile_form.save(commit=False)
            
            # Manually handle fields not in the form but present in POST
            # 1. Update User first/last name
            first_name = request.POST.get('full_name_first', '').strip()
            last_name = request.POST.get('full_name_last', '').strip()
            
            user_updated = False
            if first_name and first_name != request.user.first_name:
                request.user.first_name = first_name
                user_updated = True
            if last_name and last_name != request.user.last_name:
                request.user.last_name = last_name
                user_updated = True
            
            # Update email if provided
            email = request.POST.get('email', '').strip()
            if email and email != request.user.email:
                request.user.email = email
                user_updated = True
                
            if user_updated:
                request.user.save()
            
            # 2. Map year_section to class_section if provided and class_section is empty
            year_section = request.POST.get('year_section', '').strip()
            if year_section:
                profile.class_section = year_section
                # You might want to parse this into year_level and program if possible, 
                # but for now storing in class_section ensures data isn't lost.
            
            profile.save()
            
            # Save request
            form_request = form_request_form.save(commit=False)
            form_request.form = form
            form_request.student = request.user
            form_request.save()
            
            # Send confirmation email
            try:
                send_request_confirmation_email(form_request)
            except Exception as e:
                import logging
                logging.getLogger(__name__).error(f"Email error: {e}")
                messages.warning(request, 'Request submitted, but confirmation email could not be sent.')

            messages.success(request, 'Form request submitted successfully!')
            return redirect('my_requests')
        else:
            # Debug: Print errors to console
            print("Form Request Errors:", form_request_form.errors)
            print("Student Profile Errors:", student_profile_form.errors)
            
            # Show specific errors to user
            for field, errors in form_request_form.errors.items():
                for error in errors:
                    messages.error(request, f"Request Error ({field}): {error}")
            
            for field, errors in student_profile_form.errors.items():
                for error in errors:
                    messages.error(request, f"Profile Error ({field}): {error}")
    else:
        form_request_form = FormRequestForm()
        student_profile_form = StudentProfileUpdateForm(instance=student_profile)
    
    context = {
        'form': form,
        'form_request_form': form_request_form,
        'student_profile_form': student_profile_form,
    }
    return render(request, 'RequestForms/request_form.html', context)


@login_required(login_url='login')
def my_requests(request):
    """Display user's form requests"""
    user_requests = FormRequest.objects.filter(student=request.user)
    status = request.GET.get('status')
    
    if status:
        user_requests = user_requests.filter(status=status)
    
    context = {
        'requests': user_requests,
        'status_choices': FormRequest.STATUS_CHOICES,
        'selected_status': status,
    }
    return render(request, 'RequestForms/my_requests.html', context)


@login_required(login_url='login')
def request_detail(request, pk):
    """View details of a specific request"""
    form_request = get_object_or_404(FormRequest, pk=pk)
    
    # Check if user owns this request
    if form_request.student != request.user and not request.user.is_staff:
        messages.error(request, 'You do not have permission to view this request.')
        return redirect('my_requests')
    
    context = {
        'form_request': form_request,
    }
    return render(request, 'RequestForms/request_detail.html', context)


def signup(request):
    """User registration using Student ID instead of username"""
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            try:
                send_registration_email(user)
            except Exception as e:
                import logging
                logging.getLogger(__name__).error(f"Email error: {e}")
            auth_login(request, user)
            messages.success(request, 'Account created and logged in.')
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'RequestForms/signup.html', {'form': form})


from django.contrib.auth import logout

def logout_view(request):
    """Log out user and redirect to home"""
    logout(request)
    messages.success(request, 'Successfully logged out. Goodbye!')
    return redirect('home')


def unified_login(request):
    """Authenticate using ID Number (can be username or roll_number) for both Students and Staff"""
    if request.user.is_authenticated:
        return redirect('student_dashboard')

    if request.method == 'POST':
        identifier = request.POST.get('student_id', '').strip()
        password = request.POST.get('password', '').strip()
        remember_me = request.POST.get('remember_me') == 'on'
        
        if not identifier or not password:
            messages.error(request, 'Please provide both ID Number and password.')
            return render(request, 'RequestForms/login.html')

        # 1. Try to authenticate directly using identifier as the username
        user = authenticate(request, username=identifier, password=password)
        
        # 2. If that fails, try looking up via StudentProfile's roll_number
        if user is None:
            try:
                profile = StudentProfile.objects.select_related('user').get(roll_number=identifier)
                user = authenticate(request, username=profile.user.username, password=password)
            except StudentProfile.DoesNotExist:
                pass

        if user is not None:
            if not user.is_active:
                messages.error(request, 'This account is disabled.')
            else:
                # Check for 2FA
                try:
                    profile = user.student_profile
                except StudentProfile.DoesNotExist:
                    profile = StudentProfile.objects.create(user=user)
                
                if profile.is_2fa_enabled:
                    # Store user ID in session temporarily
                    request.session['pre_2fa_user_id'] = user.id
                    return redirect('verify_2fa_login')
                
                auth_login(request, user)
                
                # Handling Remember Me
                if not remember_me:
                    request.session.set_expiry(0) # Browser close
                
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                
                # Role-based redirection
                return redirect('student_dashboard')
        else:
            messages.error(request, 'Invalid ID Number or Password')
                
    return render(request, 'RequestForms/login.html')


# ============================================
#    ADMIN VIEWS
# ============================================

@login_required(login_url='login')
def admin_dashboard(request):
    """Admin dashboard showing request statistics"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff privileges required.')
        return redirect('home')
    
    pending_count = FormRequest.objects.filter(status='pending').count()
    approved_count = FormRequest.objects.filter(status='approved').count()
    processing_count = FormRequest.objects.filter(status='processing').count()
    rejected_count = FormRequest.objects.filter(status='rejected').count()
    completed_count = FormRequest.objects.filter(status='completed').count()
    total_count = FormRequest.objects.count()
    
    # Recent requests
    recent_requests = FormRequest.objects.filter(student__isnull=False, id__gt=0).order_by('-requested_at').select_related('student', 'form')[:10]
    
    # Calendar Events for Admin
    calendar_events = []
    admin_events_source = FormRequest.objects.exclude(status='rejected').select_related('student', 'form')
    
    for req in admin_events_source:
        status_display = "Released" if req.status == 'completed' else req.get_status_display()

        student_name = req.student.get_full_name() or req.student.username
        
        # Determine event date based on status
        if req.status == 'completed':
            date_val = req.completed_at.date() if req.completed_at else req.expected_release_date
            bg_color = '#2ecc71' # Green
        elif req.status in ['approved', 'processing']:
            date_val = req.expected_release_date
            bg_color = '#3498db' # Blue
        else: # pending
            date_val = req.requested_at.date()
            bg_color = '#f1c40f' # Yellow

        calendar_events.append({
            'title': f"{req.form.name} - {student_name} ({status_display})",
            'start': date_val.strftime('%Y-%m-%d') if date_val else req.requested_at.strftime('%Y-%m-%d'),
            'url': f"/requests/{req.pk}/",
            'backgroundColor': bg_color,
            'borderColor': bg_color,
            'extendedProps': {
                'formName': req.form.name,
                'requestDate': req.requested_at.strftime('%B %d, %Y'),
                'acceptedDate': req.approved_at.strftime('%B %d, %Y') if req.approved_at else 'N/A',
                'releaseDate': req.expected_release_date.strftime('%B %d, %Y') if req.expected_release_date else 'N/A',
                'status': status_display,
                'requestee': student_name
            }
        })
            
    import json
    context = {
        'pending_count': pending_count,
        'approved_count': approved_count,
        'processing_count': processing_count,
        'rejected_count': rejected_count,
        'completed_count': completed_count,
        'total_count': total_count,
        'recent_requests': recent_requests,
        'calendar_events': json.dumps(calendar_events),
    }
    return render(request, 'RequestForms/admin_dashboard.html', context)


@login_required(login_url='login')
def admin_profile_view(request):
    """Admin/Staff profile management page"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff privileges required.')
        return redirect('home')
    
    # Staff profiles reuse StudentProfile model or create one if missing
    profile, created = StudentProfile.objects.get_or_create(user=request.user)
    
    # Activity Statistics
    processed_count = FormRequest.objects.exclude(status='pending').count()
    pending_count = FormRequest.objects.filter(status='pending').count()
    approved_count = FormRequest.objects.filter(status='approved').count()
    rejected_count = FormRequest.objects.filter(status='rejected').count()
    
    # Mocking some security data since we don't have a login history model
    # but we can show recent login from User model (last_login)
    login_activity = [
        {'timestamp': request.user.last_login, 'action': 'Successful Login', 'device': 'Current Device'},
    ]
    
    # Handle profile picture upload (reuse logic from profile_view but simplified/adapted)
    if request.method == 'POST':
        if 'profile_picture' in request.FILES:
            profile.profile_picture = request.FILES['profile_picture']
            profile.save()
            messages.success(request, 'Profile picture updated.')
            return redirect('admin_profile')
        
        # Other profile updates
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        
        user = request.user
        if first_name: user.first_name = first_name
        if last_name: user.last_name = last_name
        if email: user.email = email
        user.save()
        
        if phone:
            profile.phone = phone
            profile.save()
            
        messages.success(request, 'Profile information updated.')
        return redirect('admin_profile')

    # Get role info
    role_name = "Staff"
    try:
        assignment = UserRoleAssignment.objects.get(user=request.user)
        role_name = assignment.role.get_role_display()
    except UserRoleAssignment.DoesNotExist:
        if request.user.is_superuser:
            role_name = "System Administrator"

    context = {
        'user': request.user,
        'profile': profile,
        'role_name': role_name,
        'processed_count': processed_count,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'login_activity': login_activity,
    }
    return render(request, 'RequestForms/admin_profile.html', context)


@login_required(login_url='login')
def admin_requests(request):
    """View all form requests for admin"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff privileges required.')
        return redirect('home')
    
    requests = FormRequest.objects.all().select_related('student', 'form', 'student__student_profile')
    status = request.GET.get('status')
    search = request.GET.get('search')
    
    if status:
        requests = requests.filter(status=status)
    
    if search:
        requests = requests.filter(
            student__username__icontains=search
        ) | requests.filter(
            student__student_profile__roll_number__icontains=search
        ) | requests.filter(
            form__name__icontains=search
        )
    
    context = {
        'requests': requests,
        'status_choices': FormRequest.STATUS_CHOICES,
        'selected_status': status,
        'search_query': search,
    }
    return render(request, 'RequestForms/admin_requests.html', context)


@login_required(login_url='login')
def accept_request(request, pk):
    """Accept a student's form request"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff privileges required.')
        return redirect('home')
    
    form_request = get_object_or_404(FormRequest, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        form_request.status = 'approved'
        form_request.approved_at = timezone.now()
        admin_notes = request.POST.get('admin_notes', '').strip()
        if admin_notes:
            if form_request.notes:
                form_request.notes += f"\n\n[Admin - {timezone.now().strftime('%Y-%m-%d %H:%M')}]: {admin_notes}"
            else:
                form_request.notes = f"[Admin - {timezone.now().strftime('%Y-%m-%d %H:%M')}]: {admin_notes}"
        form_request.save()
        
        # Send approval email
        try:
            send_request_approval_email(form_request)
        except Exception as e:
            import logging
            logging.getLogger(__name__).error(f"Email error: {e}")
            messages.warning(request, 'Request approved, but notification email could not be sent.')

        messages.success(request, f'Request from {form_request.student.get_full_name() or form_request.student.username} has been approved.')
        
        # Redirect back to where they came from
        next_url = request.POST.get('next', '')
        if next_url == 'admin_requests':
            return redirect('admin_requests')
        elif next_url == 'admin_dashboard':
            return redirect('admin_dashboard')
        else:
            return redirect('request_detail', pk=pk)
    
    return redirect('admin_requests')


@login_required(login_url='login')
def reject_request(request, pk):
    """Reject a student's form request"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff privileges required.')
        return redirect('home')
    
    form_request = get_object_or_404(FormRequest, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        form_request.status = 'rejected'
        admin_notes = request.POST.get('admin_notes', '').strip()
        if admin_notes:
            if form_request.notes:
                form_request.notes += f"\n\n[Admin - {timezone.now().strftime('%Y-%m-%d %H:%M')}]: {admin_notes}"
            else:
                form_request.notes = f"[Admin - {timezone.now().strftime('%Y-%m-%d %H:%M')}]: {admin_notes}"
        form_request.save()
        
        # Send rejection email
        try:
            send_request_rejection_email(form_request)
        except Exception as e:
            import logging
            logging.getLogger(__name__).error(f"Email error: {e}")
            messages.warning(request, 'Request rejected, but notification email could not be sent.')

        messages.success(request, f'Request from {form_request.student.get_full_name() or form_request.student.username} has been rejected.')
        
        # Redirect back to where they came from
        next_url = request.POST.get('next', '')
        if next_url == 'admin_requests':
            return redirect('admin_requests')
        elif next_url == 'admin_dashboard':
            return redirect('admin_dashboard')
        else:
            return redirect('request_detail', pk=pk)
    
    return redirect('admin_requests')

@login_required(login_url='login')
def process_request(request, pk):
    """Mark a request as processing"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff privileges required.')
        return redirect('home')
    
    form_request = get_object_or_404(FormRequest, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        form_request.status = 'processing'
        admin_notes = request.POST.get('admin_notes', '').strip()
        if admin_notes:
            if form_request.notes:
                form_request.notes += f"\n\n[Admin - {timezone.now().strftime('%Y-%m-%d %H:%M')}]: {admin_notes}"
            else:
                form_request.notes = f"[Admin - {timezone.now().strftime('%Y-%m-%d %H:%M')}]: {admin_notes}"
        form_request.save()
        
        messages.success(request, f'Request from {form_request.student.get_full_name() or form_request.student.username} is now being processed.')
        
        next_url = request.POST.get('next', '')
        if next_url == 'admin_requests':
            return redirect('admin_requests')
        else:
            return redirect('request_detail', pk=pk)
            
    return redirect('admin_requests')

@login_required(login_url='login')
def complete_request(request, pk):
    """Mark a request as completed"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff privileges required.')
        return redirect('home')
    
    form_request = get_object_or_404(FormRequest, pk=pk)
    
    if request.method == 'POST':
        from django.utils import timezone
        form_request.status = 'completed'
        form_request.completed_at = timezone.now()
        admin_notes = request.POST.get('admin_notes', '').strip()
        if admin_notes:
            if form_request.notes:
                form_request.notes += f"\n\n[Admin - {timezone.now().strftime('%Y-%m-%d %H:%M')}]: {admin_notes}"
            else:
                form_request.notes = f"[Admin - {timezone.now().strftime('%Y-%m-%d %H:%M')}]: {admin_notes}"
        
        if 'completed_document' in request.FILES:
            form_request.completed_document = request.FILES['completed_document']
            
        form_request.save()
        
        # In a real system, we would send an email here.
        # For now, we'll just add a message.
        messages.success(request, f'Request from {form_request.student.get_full_name() or form_request.student.username} has been marked as completed.')
        
        # Simulate notification
        print(f"NOTIFICATION to {form_request.student.email}: Your requested document ({form_request.form.name}) is now ready for release.")
        
        next_url = request.POST.get('next', '')
        if next_url == 'admin_requests':
            return redirect('admin_requests')
        else:
            return redirect('request_detail', pk=pk)
            
    return redirect('admin_requests')

@login_required(login_url='login')
def download_receipt(request, pk):
    """Generate and download a PDF receipt for a request"""
    form_request = get_object_or_404(FormRequest, pk=pk)
    
    # Check if user owns this request or is staff
    if form_request.student != request.user and not request.user.is_staff:
        messages.error(request, 'You do not have permission to download this receipt.')
        return redirect('my_requests')
    
    from .utils import generate_request_receipt
    pdf_buffer = generate_request_receipt(form_request)
    
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="receipt_{form_request.pk}.pdf"'
    return response

def download_forms_catalog(request):
    """Download a PDF catalog of all available forms"""
    forms = Form.objects.filter(is_active=True).order_by('category', 'name')
    
    if not forms.exists():
        messages.error(request, 'No forms available for catalog.')
        return redirect('form_list')
    
    from .utils import generate_forms_catalog
    pdf_buffer = generate_forms_catalog(forms)
    
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="forms_catalog.pdf"'
    return response

@login_required(login_url='login')
def setup_2fa(request):
    """Generate 2FA secret and show QR code"""
    profile = request.user.student_profile
    
    if profile.is_2fa_enabled:
        messages.info(request, "2FA is already enabled.")
        return redirect('settings')
        
    # Generate random secret if not already set or for reset
    secret = pyotp.random_base32()
    request.session['temp_2fa_secret'] = secret
    
    # Generate TOTP object
    totp = pyotp.TOTP(secret)
    provisioning_uri = totp.provisioning_uri(
        name=request.user.email, 
        issuer_name="EduForms"
    )
    
    # Generate QR Code image
    img = qrcode.make(provisioning_uri)
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    qr_code_base64 = base64.b64encode(buffered.getvalue()).decode()
    
    context = {
        'qr_code': qr_code_base64,
        'secret': secret,
    }
    return render(request, 'RequestForms/setup_2fa.html', context)

@login_required(login_url='login')
def verify_2fa_setup(request):
    """Confirm 2FA setup with first code"""
    if request.method == 'POST':
        otp_token = request.POST.get('otp_token', '').strip()
        secret = request.session.get('temp_2fa_secret')
        
        if not secret:
            messages.error(request, "Session expired. Please try again.")
            return redirect('setup_2fa')
            
        totp = pyotp.TOTP(secret)
        if totp.verify(otp_token):
            profile = request.user.student_profile
            profile.two_factor_secret = secret
            profile.is_2fa_enabled = True
            profile.save()
            
            # Clear session
            if 'temp_2fa_secret' in request.session:
                del request.session['temp_2fa_secret']
            
            messages.success(request, "Two-Factor Authentication has been enabled successfully!")
            return redirect('settings')
        else:
            messages.error(request, "Invalid authentication code. Please try again.")
            return redirect('setup_2fa')
            
    return redirect('setup_2fa')

@login_required(login_url='login')
def disable_2fa(request):
    """Disable 2FA for the user"""
    if request.method == 'POST':
        profile = request.user.student_profile
        profile.is_2fa_enabled = False
        profile.two_factor_secret = None
        profile.save()
        messages.success(request, "Two-Factor Authentication has been disabled.")
    return redirect('settings')

def verify_2fa_login(request):
    """Verify 2FA code during login process"""
    user_id = request.session.get('pre_2fa_user_id')
    if not user_id:
        return redirect('login')
        
    user = User.objects.get(id=user_id)
    profile = user.student_profile
    
    if request.method == 'POST':
        otp_token = request.POST.get('otp_token', '').strip()
        totp = pyotp.TOTP(profile.two_factor_secret)
        
        if totp.verify(otp_token):
            from django.contrib.auth import login as auth_login
            auth_login(request, user)
            if 'pre_2fa_user_id' in request.session:
                del request.session['pre_2fa_user_id']
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect('home')
        else:
            messages.error(request, "Invalid authentication code.")
            
    return render(request, 'RequestForms/verify_2fa.html')


@login_required
def get_pending_requests_count(request):
    """API view to return the count of pending requests for admins"""
    if not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    count = FormRequest.objects.filter(status='pending').count()
    return JsonResponse({'count': count})


class CustomPasswordResetView(PasswordResetView):
    """Override PasswordResetView to use custom form and redirect to login with a success message"""
    form_class = CustomPasswordResetForm

    def form_valid(self, form):
        messages.success(self.request, 'If an account exists with this email, a reset link has been sent. Please check your inbox and spam folder.')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('login')


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """Override PasswordResetConfirmView to redirect to login with a success message"""
    def form_valid(self, form):
        messages.success(self.request, 'Your password has been reset successfully. You can now log in with your new password.')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('login')

