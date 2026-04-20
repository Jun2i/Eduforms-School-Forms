import os
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.utils import timezone
import uuid


def profile_picture_upload_path(instance, filename):
    """
    Generate custom file path for profile pictures.
    Format: uploads/profile_pictures/studentID_timestamp.extension
    """
    # Get the student's roll number or user ID
    student_id = instance.roll_number or instance.user.id
    
    # Get file extension
    ext = os.path.splitext(filename)[1].lower()
    
    # Generate timestamp-based filename
    timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
    new_filename = f"{student_id}_{timestamp}{ext}"
    
    # Return the path
    return os.path.join('uploads/profile_pictures', new_filename)

class Form(models.Model):
    """Represents an available school form that can be requested"""
    FORM_CATEGORIES = [
        ('academic', 'Academic'),
        ('medical', 'Medical'),
        ('administrative', 'Administrative'),
        ('financial', 'Financial'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    purpose = models.TextField(blank=True, help_text="What is this document for?")
    requirements = models.TextField(blank=True, help_text="What does a student need? (One per line)")
    instructions = models.TextField(blank=True, help_text="Step-by-step instructions")
    processing_time = models.CharField(max_length=100, default="24 hours")
    category = models.CharField(max_length=20, choices=FORM_CATEGORIES)
    document = models.FileField(upload_to='forms/', validators=[FileExtensionValidator(['pdf', 'doc', 'docx'])])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name

    @property
    def file_extension(self):
        if self.document:
            return os.path.splitext(self.document.name)[1].replace('.', '').upper()
        return "UNKNOWN"


class FormRequest(models.Model):
    """Represents a student's request for a form"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]

    DELIVERY_CHOICES = [
        ('pickup', 'Pick-up'),
        ('email', 'Email'),
        ('courier', 'Courier'),
    ]
    
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name='requests')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='form_requests')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    delivery_mode = models.CharField(max_length=20, choices=DELIVERY_CHOICES, default='pickup')
    requested_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    completed_document = models.FileField(upload_to='completed_forms/', null=True, blank=True, help_text="The requested completed form")
    expected_release_date = models.DateField(null=True, blank=True, help_text="Estimated date when the document will be ready")
    notes = models.TextField(blank=True, help_text="Admin remarks or release instructions")
    reason_for_request = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-requested_at']
    
    def __str__(self):
        return f"{self.student.username} - {self.form.name}"


class StudentProfile(models.Model):
    """Extended user profile for students"""
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Prefer not to say', 'Prefer not to say'),
    ]
    
    CIVIL_STATUS_CHOICES = [
        ('Single', 'Single'),
        ('Married', 'Married'),
        ('Widowed', 'Widowed'),
    ]
    
    ENROLLMENT_STATUS_CHOICES = [
        ('Regular', 'Regular'),
        ('Irregular', 'Irregular'),
        ('Alumni', 'Alumni'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    roll_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    class_section = models.CharField(max_length=50, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to=profile_picture_upload_path, blank=True, null=True)
    
    # Personal Information
    middle_name = models.CharField(max_length=100, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True)
    civil_status = models.CharField(max_length=20, choices=CIVIL_STATUS_CHOICES, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    
    # Academic Information
    program = models.CharField(max_length=200, blank=True)
    major = models.CharField(max_length=200, blank=True)
    year_level = models.CharField(max_length=50, blank=True)
    section = models.CharField(max_length=50, blank=True)
    enrollment_status = models.CharField(max_length=20, choices=ENROLLMENT_STATUS_CHOICES, blank=True)
    academic_year = models.CharField(max_length=50, blank=True)
    semester = models.CharField(max_length=50, blank=True)
    
    # Contact Information
    address = models.TextField(blank=True)
    
    # Guardian Information
    guardian_name = models.CharField(max_length=200, blank=True)
    guardian_relationship = models.CharField(max_length=50, blank=True)
    guardian_contact = models.CharField(max_length=20, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    date_registered = models.DateTimeField(auto_now_add=True, null=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    # 2FA Information
    is_2fa_enabled = models.BooleanField(default=False)
    two_factor_secret = models.CharField(max_length=32, blank=True, null=True)
    

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.roll_number}"

class SystemSettings(models.Model):
    """Centralized system settings for the school/institution"""
    
    # School Branding
    school_name = models.CharField(max_length=200, default="School of Higher Learning")
    school_logo = models.ImageField(upload_to='branding/', null=True, blank=True)
    school_address = models.TextField(default="123 Education Street, Learning City")
    school_email = models.EmailField(default="info@school.edu")
    school_phone = models.CharField(max_length=20, default="+1-800-123-4567")
    school_website = models.URLField(default="https://www.school.edu", blank=True)
    registrar_name = models.CharField(max_length=200, default="Registrar's Office")
    registrar_contact = models.CharField(max_length=200, default="registrar@school.edu")
    
    # Academic Settings
    current_academic_year = models.CharField(max_length=50, default="2024-2025")
    current_semester = models.CharField(max_length=50, default="First Semester")
    semesters = models.CharField(
        max_length=200, 
        default="First Semester,Second Semester,Summer",
        help_text="Comma-separated list of available semesters"
    )
    
    # Request Categories (Available Forms)
    request_categories = models.TextField(
        default="Form 137 - Transcript of Records,Diploma Certificate,Good Moral Certificate,Course Description,Enrollment Verification,Grades Verification",
        help_text="Comma-separated list of available request categories"
    )
    
    # Payment Settings
    enable_payment = models.BooleanField(default=False)
    payment_currency = models.CharField(max_length=10, default="USD")
    payment_methods = models.CharField(
        max_length=200,
        default="Bank Transfer,Cash Payment,Credit Card",
        help_text="Comma-separated payment methods"
    )
    default_form_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Notification Settings
    enable_email_notifications = models.BooleanField(default=True)
    enable_sms_notifications = models.BooleanField(default=False)
    smtp_server = models.CharField(max_length=100, blank=True)
    smtp_port = models.IntegerField(default=587, blank=True)
    sms_gateway = models.CharField(max_length=100, blank=True, help_text="e.g., Twilio, AWS SNS")
    notification_email = models.EmailField(blank=True, help_text="Email for system notifications")
    
    # Deadline Settings
    enable_deadline_monitoring = models.BooleanField(default=True)
    default_deadline_days = models.IntegerField(default=30, help_text="Default deadline for request completion in days")
    
    # System Configuration
    maintenance_mode = models.BooleanField(default=False)
    maintenance_message = models.TextField(blank=True)
    require_student_verification = models.BooleanField(default=False)
    auto_archive_old_requests = models.BooleanField(default=False)
    archive_after_days = models.IntegerField(default=365, help_text="Archive requests after X days")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "System Settings"
        verbose_name_plural = "System Settings"
    
    def __str__(self):
        return f"System Settings - {self.school_name}"
    
    @classmethod
    def get_settings(cls):
        """Get or create the single settings instance"""
        settings, created = cls.objects.get_or_create(pk=1)
        return settings


class Role(models.Model):
    """Define roles for different user types"""
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('registrar', 'Registrar'),
        ('staff', 'Staff'),
        ('student', 'Student'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, unique=True)
    description = models.TextField(blank=True)
    
    # Permissions
    can_manage_forms = models.BooleanField(default=False)
    can_manage_requests = models.BooleanField(default=False)
    can_manage_users = models.BooleanField(default=False)
    can_manage_settings = models.BooleanField(default=False)
    can_view_analytics = models.BooleanField(default=False)
    can_approve_requests = models.BooleanField(default=False)
    can_verify_student = models.BooleanField(default=False)
    can_send_notifications = models.BooleanField(default=False)
    can_view_own_profile = models.BooleanField(default=True)
    can_submit_requests = models.BooleanField(default=False)
    can_view_own_requests = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['role']
    
    def __str__(self):
        return self.get_role_display()


class UserRoleAssignment(models.Model):
    """Assign roles to users"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='role_assignment')
    role = models.ForeignKey(Role, on_delete=models.PROTECT)
    assigned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "User Role Assignments"
    
    def __str__(self):
        return f"{self.user.username} - {self.role.get_role_display()}"


class RequestStatus(models.Model):
    """Status tracking for requests with descriptions"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('processing', 'Processing'),
        ('ready_for_release', 'Ready for Release'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]
    
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, primary_key=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, default="info-circle", help_text="Font Awesome icon name")
    color_code = models.CharField(max_length=20, default="#3498db", help_text="Color hex code for status")
    email_student_on_transition = models.BooleanField(default=True)
    
    class Meta:
        verbose_name_plural = "Request Statuses"
    
    def __str__(self):
        return self.get_status_display()


class ProcessingTime(models.Model):
    """Define processing times for different form types"""
    form = models.OneToOneField(Form, on_delete=models.CASCADE, related_name='processing_time_config')
    base_days = models.IntegerField(default=1, help_text="Base processing days")
    minimum_days = models.IntegerField(default=1)
    maximum_days = models.IntegerField(default=5)
    rush_available = models.BooleanField(default=False)
    rush_multiplier = models.DecimalField(max_digits=3, decimal_places=2, default=1.5, help_text="Cost multiplier for rush processing")
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = "Processing Times"
    
    def __str__(self):
        return f"{self.form.name} - {self.base_days} days"


class NotificationSettings(models.Model):
    """Configure notification preferences for users"""
    NOTIFICATION_TYPES = [
        ('request_submitted', 'Request Submitted'),
        ('status_changed', 'Status Changed'),
        ('deadline_approaching', 'Deadline Approaching'),
        ('form_available', 'New Form Available'),
        ('maintenance', 'Maintenance Notice'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_settings')
    
    # Email notifications
    email_on_request_submitted = models.BooleanField(default=True)
    email_on_status_changed = models.BooleanField(default=True)
    email_on_deadline_approaching = models.BooleanField(default=True)
    email_on_form_available = models.BooleanField(default=False)
    email_on_maintenance = models.BooleanField(default=True)
    
    # SMS notifications
    sms_on_status_changed = models.BooleanField(default=False)
    sms_on_deadline_approaching = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=20, blank=True)
    
    # Notification frequency
    notification_frequency = models.CharField(
        max_length=20,
        choices=[
            ('immediate', 'Immediate'),
            ('daily', 'Daily Digest'),
            ('weekly', 'Weekly Digest'),
        ],
        default='immediate'
    )
    
    quiet_hours_enabled = models.BooleanField(default=False)
    quiet_hours_start = models.TimeField(null=True, blank=True, help_text="e.g., 22:00")
    quiet_hours_end = models.TimeField(null=True, blank=True, help_text="e.g., 08:00")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Notification Settings"
    
    def __str__(self):
        return f"{self.user.username} - Notification Settings"