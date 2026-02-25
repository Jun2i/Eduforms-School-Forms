from django.db import migrations
import os
from django.conf import settings
from django.core.files import File


def create_forms(apps, schema_editor):
    Form = apps.get_model('RequestForms', 'Form')

    entries = [
        {
            'name': 'Form 137',
            'description': 'Official academic record (Form 137) - student transcript.',
            'category': 'academic',
            'file_rel': 'forms/form_137_placeholder.pdf',
            'is_active': True,
        },
        {
            'name': 'Good Moral Certificate',
            'description': 'Certificate of Good Moral Character issued by the administration.',
            'category': 'administrative',
            'file_rel': 'forms/good_moral_placeholder.pdf',
            'is_active': True,
        },
    ]

    for item in entries:
        # Avoid creating duplicates
        if Form.objects.filter(name=item['name']).exists():
            continue
        file_path = os.path.join(settings.MEDIA_ROOT, item['file_rel'])
        if os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                django_file = File(f)
                form = Form(name=item['name'], description=item['description'], category=item['category'], is_active=item['is_active'])
                form.document.save(os.path.basename(item['file_rel']), django_file, save=True)
        else:
            # If file not present, create the Form without a document name (shouldn't happen in normal setup)
            form = Form(name=item['name'], description=item['description'], category=item['category'], is_active=item['is_active'])
            form.save()


def delete_forms(apps, schema_editor):
    Form = apps.get_model('RequestForms', 'Form')
    Form.objects.filter(name__in=['Form 137', 'Good Moral Certificate']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('RequestForms', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_forms, delete_forms),
    ]
