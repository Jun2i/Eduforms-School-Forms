import os
import django
from django.conf import settings

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SchoolForms.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from RequestForms.models import StudentProfile
from django.core.files.uploadedfile import SimpleUploadedFile

def test_profile_upload():
    # Create a test user
    username = 'testuser_upload'
    password = 'testpassword'
    if User.objects.filter(username=username).exists():
        User.objects.get(username=username).delete()
    
    user = User.objects.create_user(username=username, password=password)
    StudentProfile.objects.create(user=user, roll_number='12345')
    
    client = Client()
    client.login(username=username, password=password)
    
    # Create a small image for testing
    image_content = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x05\x04\x04\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
    test_image = SimpleUploadedFile("test_avatar.gif", image_content, content_type="image/gif")
    
    # Data for the form (including required fields based on model/form definition)
    data = {
        'first_name': 'Test',
        'last_name': 'User',
        'email': 'test@example.com',
        'year_level': '1st Year',
        'program': 'Computer Science',
        'profile_picture': test_image
    }
    
    response = client.post('/accounts/profile/', data, format='multipart')
    
    if response.status_code == 302:
        print("Success: Redirected after POST (likely success)")
    else:
        print(f"Failed: Status code {response.status_code}")
        # print(response.content.decode()) # Uncomment if needed for debugging

    # Verify the profile picture was updated
    user.refresh_from_db()
    profile = user.student_profile
    if profile.profile_picture and 'test_avatar' in profile.profile_picture.name:
        print(f"Success: Profile picture updated to {profile.profile_picture.name}")
    else:
        print("Failed: Profile picture not updated")

if __name__ == '__main__':
    try:
        test_profile_upload()
    except Exception as e:
        print(f"Error: {e}")
