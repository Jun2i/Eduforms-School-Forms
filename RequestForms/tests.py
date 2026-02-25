from django.test import TestCase, Client
from django.contrib.auth.models import User
from .models import Form, FormRequest, StudentProfile
from .utils import generate_request_receipt
from django.utils import timezone
import io

class RequestSystemTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.student_user = User.objects.create_user(username='student', password='password')
        self.admin_user = User.objects.create_superuser(username='admin', password='password', is_staff=True)
        self.form = Form.objects.create(
            name='Test Form',
            description='Test Description',
            category='academic',
            processing_time='24h'
        )
        StudentProfile.objects.create(user=self.student_user, roll_number='S123')

    def test_request_creation(self):
        self.client.login(username='student', password='password')
        request_data = {
            'delivery_mode': 'courier',
            'reason_for_request': 'Work requirement'
        }
        # Note: In the view, it also updates profile. 
        # Here we test the model and status logic.
        req = FormRequest.objects.create(
            form=self.form,
            student=self.student_user,
            delivery_mode='courier',
            reason_for_request='Work requirement'
        )
        self.assertEqual(req.status, 'pending')
        self.assertEqual(req.delivery_mode, 'courier')

    def test_admin_flow(self):
        req = FormRequest.objects.create(
            form=self.form,
            student=self.student_user,
            delivery_mode='pickup'
        )
        
        # Accept
        self.client.login(username='admin', password='password')
        response = self.client.post(f'/manage/requests/{req.pk}/accept/', {'admin_notes': 'Accepted'})
        req.refresh_from_db()
        self.assertEqual(req.status, 'approved')
        self.assertIn('Accepted', req.notes)
        
        # Process
        response = self.client.post(f'/manage/requests/{req.pk}/process/', {'admin_notes': 'Processing now'})
        req.refresh_from_db()
        self.assertEqual(req.status, 'processing')
        
        # Complete
        response = self.client.post(f'/manage/requests/{req.pk}/complete/', {'admin_notes': 'Ready for pickup'})
        req.refresh_from_db()
        self.assertEqual(req.status, 'completed')
        self.assertIsNotNone(req.completed_at)

    def test_receipt_generation(self):
        req = FormRequest.objects.create(
            form=self.form,
            student=self.student_user,
            delivery_mode='email'
        )
        buffer = generate_request_receipt(req)
        self.assertIsInstance(buffer, io.BytesIO)
        self.assertGreater(buffer.getbuffer().nbytes, 0)
<<<<<<< HEAD

    def test_admin_profile_access(self):
        # Student should be redirected or get error
        self.client.login(username='student', password='password')
        response = self.client.get('/staff/profile/')
        self.assertEqual(response.status_code, 302) # Redirect to home with error
        
        # Admin should access
        self.client.login(username='admin', password='password')
        response = self.client.get('/staff/profile/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Admin Profile')
        self.assertContains(response, 'Activity Overview')
=======
>>>>>>> c06ad27a4672f35e19d491b909dbda4bac1618ed
