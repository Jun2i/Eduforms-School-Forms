from django import forms
from .models import (FormRequest, StudentProfile, SystemSettings, Role, 
                     UserRoleAssignment, NotificationSettings)
import django.forms as django_forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, PasswordResetForm
from django.db.models import Q

class CustomPasswordResetForm(PasswordResetForm):
    """Custom password reset form that accepts ID Number (username) or Email"""
    email = forms.CharField(
        label="ID Number or Email",
        max_length=254,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your ID Number or Email'})
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not self.get_users(email).exists():
            raise forms.ValidationError("Account not found")
        return email

    def get_users(self, email):
        """Given an ID Number or Email, find the user(s) uniquely and strictly"""
        # Find all matching active users
        users = User.objects.filter(
            Q(email__iexact=email) | Q(username__iexact=email)
        ).filter(is_active=True).distinct()
        
        # If no users found, return empty queryset
        if not users.exists():
            return users
            
        # If multiple users found, pick the primary one
        # Use .filter(pk=...).distinct()[:1] to ensure it's a QuerySet 
        # that Django's PasswordResetForm.save() can only iterate over ONCE.
        staff = users.filter(is_staff=True).first()
        primary_user = staff if staff else users.order_by('date_joined').first()
        
        return User.objects.filter(pk=primary_user.pk)

class FormRequestForm(forms.ModelForm):
    class Meta:
        model = FormRequest
        fields = ['delivery_mode', 'reason_for_request']
        widgets = {
            'delivery_mode': forms.Select(attrs={
                'class': 'form-control',
            }),
            'reason_for_request': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Please provide a reason for requesting this form (optional)',
            }),
        }


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['roll_number', 'class_section', 'phone', 'date_of_birth']
        widgets = {
            'roll_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your roll number',
            }),
            'class_section': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 12-A',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your phone number',
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
        }


class StudentProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = [
            'middle_name', 'roll_number', 'class_section', 'phone', 'date_of_birth',
            'gender', 'civil_status', 'nationality', 'program', 'major', 'year_level',
            'section', 'enrollment_status', 'academic_year', 'semester', 'address',
            'guardian_name', 'guardian_relationship', 'guardian_contact', 'profile_picture'
        ]
        widgets = {
            'roll_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your roll number',
            }),
            'class_section': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 12-A',
            }),
            'middle_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Middle Name (optional)',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your phone number',
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'gender': forms.Select(attrs={
                'class': 'form-control',
            }),
            'civil_status': forms.Select(attrs={
                'class': 'form-control',
            }),
            'nationality': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your nationality',
            }),
            'program': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Bachelor of Science',
            }),
            'major': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your major',
            }),
            'year_level': forms.Select(attrs={
                'class': 'form-control',
            }),
            'section': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Section',
            }),
            'enrollment_status': forms.Select(attrs={
                'class': 'form-control',
            }),
            'academic_year': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 2023-2024',
            }),
            'semester': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 1st Semester',
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Your home address',
            }),
            'guardian_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Guardian\'s name',
            }),
            'guardian_relationship': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Father, Mother, Sister',
            }),
            'guardian_contact': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Guardian\'s phone number',
            }),
            'profile_picture': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/jpeg,image/png',
            }),
        }
    
    def clean_roll_number(self):
        roll_number = self.cleaned_data.get('roll_number')
        if roll_number:
            # Check if another profile has this roll_number
            existing = StudentProfile.objects.filter(roll_number=roll_number).exclude(pk=self.instance.pk)
            if existing.exists():
                raise forms.ValidationError('A student with this roll number already exists.')
        return roll_number
    
    def clean_profile_picture(self):
        profile_picture = self.cleaned_data.get('profile_picture')
        if profile_picture:
            # Check file size (max 2MB)
            max_size_mb = 2
            max_size_bytes = max_size_mb * 1024 * 1024
            
            if profile_picture.size > max_size_bytes:
                raise forms.ValidationError(
                    f'Profile picture size should not exceed {max_size_mb}MB. '
                    f'Current size: {round(profile_picture.size / (1024*1024), 2)}MB'
                )
            
            # Check file type
            allowed_mime_types = ['image/jpeg', 'image/png']
            if profile_picture.content_type not in allowed_mime_types:
                raise forms.ValidationError(
                    f'Only JPEG and PNG images are allowed. '
                    f'Current format: {profile_picture.content_type}'
                )
            
            # Check file extension
            import os
            ext = os.path.splitext(profile_picture.name)[1].lower()
            if ext not in ['.jpg', '.jpeg', '.png']:
                raise forms.ValidationError(
                    f'Invalid file extension. Only .jpg, .jpeg, and .png are allowed. '
                    f'Your file: {ext}'
                )
        
        return profile_picture


from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms as django_forms


class SignUpForm(UserCreationForm):
    """Signup form that includes full name and Student ID (roll_number)"""
    full_name = django_forms.CharField(max_length=255, required=True, widget=django_forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Full Name',
        'autofocus': 'autofocus'
    }))
    student_id = django_forms.CharField(max_length=50, required=True, widget=django_forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Student ID'
    }))
    email = django_forms.EmailField(required=True, widget=django_forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Email Address'
    }))

    class Meta:
        model = User
        fields = ('password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure password fields render with the correct classes/placeholders
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password', 'id': 'id_password1'})
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password', 'id': 'id_password2'})

    def clean_student_id(self):
        roll = self.cleaned_data.get('student_id')
        if StudentProfile.objects.filter(roll_number=roll).exists():
            raise django_forms.ValidationError('A user with this Student ID already exists.')
        # Also check if a User with this username (student ID) already exists
        if User.objects.filter(username=roll).exists():
            raise django_forms.ValidationError('A user with this Student ID already exists.')
        return roll

    def clean(self):
        cleaned = super().clean()
        pw1 = cleaned.get('password1')
        pw2 = cleaned.get('password2')
        if pw1 and pw2 and pw1 != pw2:
            raise django_forms.ValidationError('Passwords do not match. Please make sure they are the same.')
        return cleaned

    def save(self, commit=True):
        from django.db import transaction
        user = super().save(commit=False)
        roll = self.cleaned_data['student_id']
        name = self.cleaned_data['full_name']
        email = self.cleaned_data.get('email', '')
        
        # Split full name into first and last name
        name_parts = name.strip().split(' ', 1)
        user.first_name = name_parts[0]
        if len(name_parts) > 1:
            user.last_name = name_parts[1]
            
        # Use roll_number as the username to satisfy Django's User model and existing login logic
        user.username = roll
        user.email = email
        
        if commit:
            with transaction.atomic():
                user.save()
                StudentProfile.objects.update_or_create(user=user, defaults={'roll_number': roll, 'class_section': ''})
        return user

class StaffSignUpForm(UserCreationForm):
    """Signup form for administrative staff"""
    full_name = django_forms.CharField(max_length=255, required=True, widget=django_forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Full Name',
        'autofocus': 'autofocus'
    }))
    username = django_forms.CharField(max_length=150, required=True, widget=django_forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Staff ID'
    }))
    email = django_forms.EmailField(required=True, widget=django_forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Email Address'
    }))

    class Meta:
        model = User
        fields = ('username',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password', 'id': 'id_password1'})
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password', 'id': 'id_password2'})

    def save(self, commit=True):
        user = super().save(commit=False)
        name = self.cleaned_data['full_name']
        email = self.cleaned_data.get('email', '')
        name_parts = name.strip().split(' ', 1)
        user.first_name = name_parts[0]
        if len(name_parts) > 1:
            user.last_name = name_parts[1]
        
        user.email = email
        user.is_staff = True
        if commit:
            user.save()
        return user

# System Settings Forms

class SystemSettingsForm(forms.ModelForm):
    """Form for managing system-wide settings"""
    
    class Meta:
        model = SystemSettings
        fields = [
            'school_name', 'school_logo', 'school_address', 'school_email', 
            'school_phone', 'school_website', 'registrar_name', 'registrar_contact',
            'current_academic_year', 'current_semester', 'semesters',
            'request_categories', 'enable_payment', 'payment_currency', 
            'payment_methods', 'default_form_fee', 'enable_email_notifications',
            'enable_sms_notifications', 'smtp_server', 'smtp_port', 'sms_gateway',
            'notification_email', 'enable_deadline_monitoring', 'default_deadline_days',
            'maintenance_mode', 'maintenance_message', 'require_student_verification',
            'auto_archive_old_requests', 'archive_after_days'
        ]
        widgets = {
            'school_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'School Name'}),
            'school_logo': forms.FileInput(attrs={'class': 'form-control'}),
            'school_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'school_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'school_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'school_website': forms.URLInput(attrs={'class': 'form-control'}),
            'registrar_name': forms.TextInput(attrs={'class': 'form-control'}),
            'registrar_contact': forms.TextInput(attrs={'class': 'form-control'}),
            'current_academic_year': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '2024-2025'}),
            'current_semester': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Semester'}),
            'semesters': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'First Semester, Second Semester, Summer'}),
            'request_categories': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Form 137, Transcript, etc.'}),
            'enable_payment': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'payment_currency': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'USD'}),
            'payment_methods': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'default_form_fee': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'enable_email_notifications': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'enable_sms_notifications': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'smtp_server': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'mail.example.com'}),
            'smtp_port': forms.NumberInput(attrs={'class': 'form-control'}),
            'sms_gateway': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Twilio'}),
            'notification_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'enable_deadline_monitoring': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'default_deadline_days': forms.NumberInput(attrs={'class': 'form-control'}),
            'maintenance_mode': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'maintenance_message': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'require_student_verification': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'auto_archive_old_requests': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'archive_after_days': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class RoleForm(forms.ModelForm):
    """Form for managing user roles"""
    
    class Meta:
        model = Role
        fields = [
            'role', 'description', 'can_manage_forms', 'can_manage_requests',
            'can_manage_users', 'can_manage_settings', 'can_view_analytics',
            'can_approve_requests', 'can_verify_student', 'can_send_notifications',
            'can_view_own_profile', 'can_submit_requests', 'can_view_own_requests'
        ]
        widgets = {
            'role': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'can_manage_forms': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_manage_requests': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_manage_users': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_manage_settings': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_view_analytics': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_approve_requests': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_verify_student': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_send_notifications': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_view_own_profile': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_submit_requests': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'can_view_own_requests': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class NotificationSettingsForm(forms.ModelForm):
    """Form for managing user notification preferences"""
    
    class Meta:
        model = NotificationSettings
        fields = [
            'email_on_request_submitted', 'email_on_status_changed',
            'email_on_deadline_approaching', 'email_on_form_available',
            'email_on_maintenance', 'sms_on_status_changed',
            'sms_on_deadline_approaching', 'phone_number', 'notification_frequency',
            'quiet_hours_enabled', 'quiet_hours_start', 'quiet_hours_end'
        ]
        widgets = {
            'email_on_request_submitted': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_on_status_changed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_on_deadline_approaching': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_on_form_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_on_maintenance': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'sms_on_status_changed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'sms_on_deadline_approaching': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1-800-123-4567'}),
            'notification_frequency': forms.Select(attrs={'class': 'form-control'}),
            'quiet_hours_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'quiet_hours_start': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'quiet_hours_end': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }