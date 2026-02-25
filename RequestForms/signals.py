from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import StudentProfile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Automatically create a StudentProfile for every new User"""
    if created:
        StudentProfile.objects.get_or_create(user=instance, defaults={'roll_number': instance.username})

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Ensure the profile is saved when the user is saved"""
    if hasattr(instance, 'student_profile'):
        instance.student_profile.save()
    else:
        # For existing users who might not have a profile yet
        StudentProfile.objects.get_or_create(user=instance)
