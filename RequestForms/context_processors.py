from .models import FormRequest

def request_counts(request):
    """
    Context processor to provide request counts globally in templates.
    """
    context = {}
    if request.user.is_authenticated:
        if request.user.is_staff:
            # For admin/staff, show total counts for all statuses
            all_requests = FormRequest.objects.all()
            context['global_pending_count'] = all_requests.filter(status='pending').count()
            context['global_approved_count'] = all_requests.filter(status='approved').count()
            context['global_processing_count'] = all_requests.filter(status='processing').count()
            context['global_completed_count'] = all_requests.filter(status='completed').count()
            context['global_rejected_count'] = all_requests.filter(status='rejected').count()
            context['global_total_requests'] = all_requests.count()
        else:
            # For students, show their own request counts
            student_requests = FormRequest.objects.filter(student=request.user)
            context['user_pending_count'] = student_requests.filter(status='pending').count()
            context['user_approved_count'] = student_requests.filter(status='approved').count()
            context['user_processing_count'] = student_requests.filter(status='processing').count()
            context['user_completed_count'] = student_requests.filter(status='completed').count()
            context['user_rejected_count'] = student_requests.filter(status='rejected').count()
            context['user_total_requests'] = student_requests.count()
            
    return context
