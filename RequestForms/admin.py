from django.contrib import admin
from .models import (Form, FormRequest, StudentProfile, SystemSettings, Role, 
                     UserRoleAssignment, RequestStatus, ProcessingTime, NotificationSettings)


@admin.register(Form)
class FormAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'is_active', 'created_at', 'updated_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'category')
        }),
        ('Document', {
            'fields': ('document',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FormRequest)
class FormRequestAdmin(admin.ModelAdmin):
    list_display = ('form', 'student', 'status', 'requested_at', 'approved_at', 'completed_at')
    list_filter = ('status', 'requested_at', 'form__category')
    search_fields = ('student__username', 'student__first_name', 'form__name')
    readonly_fields = ('requested_at', 'approved_at', 'completed_at')
    
    fieldsets = (
        ('Request Information', {
            'fields': ('form', 'student', 'reason_for_request')
        }),
        ('Status', {
            'fields': ('status', 'notes')
        }),
        ('Timestamps', {
            'fields': ('requested_at', 'approved_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_requests', 'reject_requests', 'mark_completed']
    
    def approve_requests(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(status='approved', approved_at=timezone.now())
        self.message_user(request, f'{updated} requests approved.')
    approve_requests.short_description = 'Approve selected requests'
    
    def reject_requests(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} requests rejected.')
    reject_requests.short_description = 'Reject selected requests'
    
    def mark_completed(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(status='completed', completed_at=timezone.now())
        self.message_user(request, f'{updated} requests marked as completed.')
    mark_completed.short_description = 'Mark selected requests as completed'


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'roll_number', 'class_section', 'phone', 'created_at')
    list_filter = ('class_section', 'created_at')
    search_fields = ('user__username', 'user__first_name', 'roll_number')
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Student Details', {
            'fields': ('roll_number', 'class_section', 'phone', 'date_of_birth')
        }),
        ('Account Info', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

# System Settings Admin Registration

@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    list_display = ('school_name', 'current_academic_year', 'current_semester', 'enable_payment')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('School Information', {
            'fields': ('school_name', 'school_logo', 'school_address', 'school_email', 'school_phone', 'school_website')
        }),
        ('Registrar Information', {
            'fields': ('registrar_name', 'registrar_contact')
        }),
        ('Academic Settings', {
            'fields': ('current_academic_year', 'current_semester', 'semesters')
        }),
        ('Request Management', {
            'fields': ('request_categories', 'enable_deadline_monitoring', 'default_deadline_days')
        }),
        ('Payment Configuration', {
            'fields': ('enable_payment', 'payment_currency', 'payment_methods', 'default_form_fee')
        }),
        ('Notifications', {
            'fields': ('enable_email_notifications', 'enable_sms_notifications', 'smtp_server', 
                      'smtp_port', 'sms_gateway', 'notification_email')
        }),
        ('System Settings', {
            'fields': ('maintenance_mode', 'maintenance_message', 'require_student_verification',
                      'auto_archive_old_requests', 'archive_after_days')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('role', 'description')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Role Information', {
            'fields': ('role', 'description')
        }),
        ('System Management', {
            'fields': ('can_manage_settings', 'can_manage_users')
        }),
        ('Request Management', {
            'fields': ('can_manage_forms', 'can_manage_requests', 'can_approve_requests', 'can_verify_student')
        }),
        ('Communication', {
            'fields': ('can_send_notifications',)
        }),
        ('Analytics', {
            'fields': ('can_view_analytics',)
        }),
        ('User Permissions', {
            'fields': ('can_view_own_profile', 'can_submit_requests', 'can_view_own_requests')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(UserRoleAssignment)
class UserRoleAssignmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'assigned_at')
    list_filter = ('role', 'assigned_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('assigned_at',)


@admin.register(RequestStatus)
class RequestStatusAdmin(admin.ModelAdmin):
    list_display = ('status', 'description', 'email_student_on_transition', 'color_code')
    readonly_fields = ('status',)


@admin.register(ProcessingTime)
class ProcessingTimeAdmin(admin.ModelAdmin):
    list_display = ('form', 'base_days', 'minimum_days', 'maximum_days', 'rush_available')
    list_filter = ('rush_available', 'form__category')
    search_fields = ('form__name',)


@admin.register(NotificationSettings)
class NotificationSettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_frequency', 'quiet_hours_enabled')
    list_filter = ('notification_frequency', 'quiet_hours_enabled')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')