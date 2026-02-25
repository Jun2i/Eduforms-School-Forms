

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('RequestForms', '0002_add_default_forms'),
    ]

    operations = [
        migrations.AddField(
            model_name='studentprofile',
            name='profile_picture',
            field=models.ImageField(blank=True, default='profile_pics/default.jpg', upload_to='profile_pics/'),
        ),
    ]
