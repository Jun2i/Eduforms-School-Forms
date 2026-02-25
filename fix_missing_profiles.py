import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SchoolForms.settings')
django.setup()

from django.contrib.auth.models import User
from RequestForms.models import StudentProfile

def create_missing_profiles():
    print("Checking for users without profiles...")
    users_without_profile = User.objects.filter(student_profile__isnull=True)
    count = 0
    for user in users_without_profile:
        StudentProfile.objects.get_or_create(user=user)
        count += 1
    print(f"Created {count} missing profiles.")

if __name__ == "__main__":
    create_missing_profiles()
