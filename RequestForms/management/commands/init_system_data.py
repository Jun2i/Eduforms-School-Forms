from django.core.management.base import BaseCommand
from RequestForms.models import Role, RequestStatus


class Command(BaseCommand):
    help = 'Initialize default roles and request statuses'

    def handle(self, *args, **options):
        # Create default roles
        roles_data = [
            {
                'role': 'admin',
                'description': 'Administrator with full system access',
                'can_manage_forms': True,
                'can_manage_requests': True,
                'can_manage_users': True,
                'can_manage_settings': True,
                'can_view_analytics': True,
                'can_approve_requests': True,
                'can_verify_student': True,
                'can_send_notifications': True,
                'can_view_own_profile': True,
                'can_submit_requests': False,
                'can_view_own_requests': False,
            },
            {
                'role': 'registrar',
                'description': 'Registrar office staff',
                'can_manage_forms': True,
                'can_manage_requests': True,
                'can_manage_users': False,
                'can_manage_settings': False,
                'can_view_analytics': True,
                'can_approve_requests': True,
                'can_verify_student': True,
                'can_send_notifications': True,
                'can_view_own_profile': True,
                'can_submit_requests': False,
                'can_view_own_requests': False,
            },
            {
                'role': 'staff',
                'description': 'Administrative staff',
                'can_manage_forms': False,
                'can_manage_requests': True,
                'can_manage_users': False,
                'can_manage_settings': False,
                'can_view_analytics': False,
                'can_approve_requests': True,
                'can_verify_student': True,
                'can_send_notifications': False,
                'can_view_own_profile': True,
                'can_submit_requests': False,
                'can_view_own_requests': False,
            },
            {
                'role': 'student',
                'description': 'Student user',
                'can_manage_forms': False,
                'can_manage_requests': False,
                'can_manage_users': False,
                'can_manage_settings': False,
                'can_view_analytics': False,
                'can_approve_requests': False,
                'can_verify_student': False,
                'can_send_notifications': False,
                'can_view_own_profile': True,
                'can_submit_requests': True,
                'can_view_own_requests': True,
            },
        ]

        for role_data in roles_data:
            role, created = Role.objects.get_or_create(role=role_data['role'])
            if created:
                for key, value in role_data.items():
                    if key != 'role':
                        setattr(role, key, value)
                role.save()
                self.stdout.write(self.style.SUCCESS(f'Created role: {role.get_role_display()}'))
            else:
                self.stdout.write(f'Role {role.get_role_display()} already exists')

        # Create default request statuses
        statuses_data = [
            {
                'status': 'pending',
                'description': 'Request has been submitted and is awaiting verification',
                'icon': 'hourglass-start',
                'color_code': '#FFC107',
            },
            {
                'status': 'verified',
                'description': 'Student information has been verified',
                'icon': 'user-check',
                'color_code': '#17A2B8',
            },
            {
                'status': 'processing',
                'description': 'Request is being processed',
                'icon': 'spinner',
                'color_code': '#007BFF',
            },
            {
                'status': 'ready_for_release',
                'description': 'Document is ready to be released',
                'icon': 'box-open',
                'color_code': '#28A745',
            },
            {
                'status': 'completed',
                'description': 'Request has been completed and delivered',
                'icon': 'check-circle',
                'color_code': '#20C997',
            },
            {
                'status': 'rejected',
                'description': 'Request was rejected',
                'icon': 'times-circle',
                'color_code': '#DC3545',
            },
        ]

        for status_data in statuses_data:
            status, created = RequestStatus.objects.get_or_create(
                status=status_data['status'],
                defaults=status_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created status: {status.get_status_display()}'))
            else:
                self.stdout.write(f'Status {status.get_status_display()} already exists')

        self.stdout.write(self.style.SUCCESS('Successfully initialized system data!'))
