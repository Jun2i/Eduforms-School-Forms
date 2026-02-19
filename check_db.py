import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SchoolForms.settings')
django.setup()
from RequestForms.models import FormRequest
for r in FormRequest.objects.all()[:20]:
    print(f'ID: {repr(r.pk)}, type: {type(r.pk)}')