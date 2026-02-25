import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SchoolForms.settings')
django.setup()

from RequestForms.models import StudentProfile

orphans = list(StudentProfile.objects.filter(roll_number__isnull=True)) + list(StudentProfile.objects.filter(roll_number=''))
print(f"Found {len(orphans)} orphan profiles")
for p in orphans:
    p.roll_number = p.user.username
    p.save()
    print(f"  Fixed: Profile {p.id} -> roll_number={p.roll_number}")

print("Done!")
