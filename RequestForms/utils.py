import io
import qrcode
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import SystemSettings
import logging

logger = logging.getLogger(__name__)

def generate_request_receipt(form_request):
    """
    Generates a PDF receipt for a form request.
    Includes request details and a QR code for verification.
    """
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Header
    p.setFont("Helvetica-Bold", 18)
    p.drawString(1 * inch, height - 1 * inch, "SCHOOL DOCUMENT REQUEST RECEIPT")
    
    p.setStrokeColor(colors.black)
    p.line(1 * inch, height - 1.1 * inch, 7.5 * inch, height - 1.1 * inch)

    # Content
    p.setFont("Helvetica", 12)
    y_position = height - 1.5 * inch
    
    details = [
        ("Request ID:", f"#{form_request.pk}"),
        ("Student Name:", f"{form_request.student.get_full_name() or form_request.student.username}"),
        ("Student ID:", f"{form_request.student.student_profile.roll_number if hasattr(form_request.student, 'student_profile') else 'N/A'}"),
        ("Document Type:", f"{form_request.form.name}"),
        ("Category:", f"{form_request.form.get_category_display()}"),
        ("Delivery Mode:", f"{form_request.get_delivery_mode_display()}"),
        ("Requested At:", f"{form_request.requested_at.strftime('%Y-%m-%d %H:%M')}"),
        ("Status:", f"{form_request.get_status_display()}"),
    ]
    
    if form_request.completed_at:
        details.append(("Completed At:", form_request.completed_at.strftime('%Y-%m-%d %H:%M')))

    for label, value in details:
        p.setFont("Helvetica-Bold", 12)
        p.drawString(1 * inch, y_position, label)
        p.setFont("Helvetica", 12)
        p.drawString(2.5 * inch, y_position, value)
        y_position -= 0.3 * inch

    # Add Admin Notes if any
    if form_request.notes:
        p.setFont("Helvetica-Bold", 12)
        p.drawString(1 * inch, y_position - 0.2 * inch, "Admin Remarks:")
        y_position -= 0.5 * inch
        
        styles = getSampleStyleSheet()
        style = styles["Normal"]
        style.fontSize = 10
        style.leading = 12
        
        # Use simple wrapping for notes
        wrapped_notes = form_request.notes.replace('\n', '<br/>')
        para = Paragraph(wrapped_notes, style)
        para.wrapOn(p, 6 * inch, 2 * inch)
        para.drawOn(p, 1 * inch, y_position - para.height)
        y_position -= (para.height + 0.5 * inch)

    # Generate QR Code
    # The QR code will contain the verification URL (simulated)
    qr_data = f"https://school.edu/verify/request/{form_request.pk}"
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save QR image to memory
    qr_buffer = io.BytesIO()
    img.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)
    
    # Draw QR code on PDF
    from reportlab.lib.utils import ImageReader
    p.drawImage(ImageReader(qr_buffer), 5.5 * inch, height - 3.5 * inch, width=2*inch, height=2*inch)
    
    p.setFont("Helvetica-Oblique", 8)
    p.drawString(5.5 * inch, height - 3.6 * inch, "Scan to verify document")

    # Footer
    p.setFont("Helvetica", 10)
    p.drawString(1 * inch, 1 * inch, "This is a computer-generated receipt. No signature required.")
    p.drawString(1 * inch, 0.8 * inch, f"Generated on: {form_request.requested_at.strftime('%Y-%m-%d')}")

    p.showPage()
    p.save()
    
    buffer.seek(0)
    return buffer


def send_school_email(subject_template, html_template, context, recipient_list):
    """
    Generic function to send school-branded emails.
    """
    settings_obj = SystemSettings.get_settings()
    
    # Add branding info to context
    context.update({
        'school_name': settings_obj.school_name,
        'school_address': settings_obj.school_address,
        'school_email': settings_obj.school_email,
        'school_phone': settings_obj.school_phone,
        'school_website': settings_obj.school_website,
        'registrar_name': settings_obj.registrar_name,
        'registrar_contact': settings_obj.registrar_contact,
        'site_url': f"http://{getattr(settings, 'SITE_DOMAIN', '127.0.0.1:8000')}"
    })
    
    try:
        subject = render_to_string(subject_template, context).strip()
        html_content = render_to_string(html_template, context)
        text_content = strip_tags(html_content)
        
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@school.edu')
        
        msg = EmailMultiAlternatives(subject, text_content, from_email, recipient_list)
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {recipient_list}: {str(e)}")
        return False


def send_request_confirmation_email(form_request):
    """
    Sends a confirmation email to the student after submitting a request.
    """
    if not form_request.student.email:
        logger.warning(f"No email found for student {form_request.student.username}")
        return False
        
    context = {
        'full_name': form_request.student.get_full_name() or form_request.student.username,
        'student_id': getattr(form_request.student.student_profile, 'roll_number', form_request.student.username),
        'form_name': form_request.form.name,
        'submission_date': form_request.requested_at.strftime('%B %d, %Y at %I:%M %p'),
        'request_id': form_request.id,
        'request_status': form_request.get_status_display(),
    }
    
    return send_school_email(
        'RequestForms/emails/confirmation_subject.txt',
        'RequestForms/emails/confirmation_email.html',
        context,
        [form_request.student.email]
    )


def send_request_approval_email(form_request):
    """
    Sends an approval email to the student.
    """
    if not form_request.student.email:
        return False
        
    context = {
        'full_name': form_request.student.get_full_name() or form_request.student.username,
        'form_name': form_request.form.name,
        'request_id': form_request.id,
        'instructions': form_request.form.instructions or "Please visit the Registrar's Office to claim your document.",
        'admin_notes': form_request.notes,
    }
    
    return send_school_email(
        'RequestForms/emails/approval_subject.txt',
        'RequestForms/emails/approval_email.html',
        context,
        [form_request.student.email]
    )


def send_request_rejection_email(form_request):
    """
    Sends a rejection email to the student.
    """
    if not form_request.student.email:
        return False
        
    context = {
        'full_name': form_request.student.get_full_name() or form_request.student.username,
        'form_name': form_request.form.name,
        'request_id': form_request.id,
        'admin_notes': form_request.notes,
    }
    
    return send_school_email(
        'RequestForms/emails/rejection_subject.txt',
        'RequestForms/emails/rejection_email.html',
        context,
        [form_request.student.email]
    )


def send_registration_email(user):
    """
    Sends a welcome email to the user upon registration.
    """
    if not user.email:
        return False
        
    context = {
        'full_name': user.get_full_name() or user.username,
        'username': user.username,
    }
    
    return send_school_email(
        'RequestForms/emails/welcome_subject.txt',
        'RequestForms/emails/welcome_email.html',
        context,
        [user.email]
    )

def generate_forms_catalog(forms):
    """
    Generates a PDF catalog of all available forms.
    """
    from datetime import datetime
    from django.utils.html import escape
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Title
    p.setFont("Helvetica-Bold", 20)
    p.drawString(1 * inch, height - 1 * inch, "AVAILABLE FORMS CATALOG")
    
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.grey)
    p.drawString(1 * inch, height - 1.3 * inch, f"Generated on: {datetime.now().strftime('%B %d, %Y')}")
    
    # Divider line
    p.setStrokeColor(colors.HexColor("#4f46e5"))
    p.setLineWidth(2)
    p.line(1 * inch, height - 1.4 * inch, 7.5 * inch, height - 1.4 * inch)
    
    y_position = height - 1.8 * inch
    current_page = 1
    forms_per_page = 4
    form_count = 0
    
    for index, form in enumerate(forms):
        # Add new page if needed
        if form_count >= forms_per_page:
            # Footer
            p.setFont("Helvetica-Oblique", 8)
            p.setFillColor(colors.grey)
            p.drawString(1 * inch, 0.5 * inch, f"Page {current_page}")
            
            p.showPage()
            current_page += 1
            form_count = 0
            y_position = height - 1 * inch
            
            # New page title
            p.setFont("Helvetica-Bold", 12)
            p.setFillColor(colors.black)
            p.drawString(1 * inch, y_position, "AVAILABLE FORMS CATALOG (continued)")
            y_position -= 0.4 * inch
        
        # Form header
        p.setFont("Helvetica-Bold", 13)
        p.setFillColor(colors.HexColor("#4f46e5"))
        
        # Form number and name
        form_display = f"{index + 1}. {form.name}"
        p.drawString(1 * inch, y_position, form_display)
        y_position -= 0.25 * inch
        
        # Category badge
        p.setFont("Helvetica-Bold", 9)
        p.setFillColor(colors.HexColor("#10b981"))
        p.drawString(1.2 * inch, y_position, f"Category: {form.get_category_display()}")
        y_position -= 0.2 * inch
        
        # Description
        p.setFont("Helvetica", 10)
        p.setFillColor(colors.HexColor("#475569"))
        
        # Wrap description text
        description = form.description[:200]
        if len(form.description) > 200:
            description += "..."
        
        max_width = 6 * inch
        words = description.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + word + " "
            if p.stringWidth(test_line, "Helvetica", 10) < max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word + " "
        if current_line:
            lines.append(current_line)
        
        for line in lines[:2]:  # Max 2 lines for description
            p.drawString(1.2 * inch, y_position, line.strip())
            y_position -= 0.18 * inch
        
        # Form details
        p.setFont("Helvetica", 9)
        p.setFillColor(colors.black)
        
        details_y = y_position
        p.drawString(1.2 * inch, details_y, f"File Type: {form.file_extension}")
        p.drawString(3.5 * inch, details_y, f"Processing Time: {form.processing_time}")
        details_y -= 0.18 * inch
        
        # Requirements
        if form.requirements:
            reqs = form.requirements.split('\n')[:2]
            p.setFont("Helvetica-Bold", 9)
            p.drawString(1.2 * inch, details_y, "Requirements:")
            details_y -= 0.15 * inch
            
            p.setFont("Helvetica", 8)
            for req in reqs:
                if req.strip():
                    p.drawString(1.4 * inch, details_y, f"• {req.strip()[:60]}")
                    details_y -= 0.15 * inch
        
        y_position = details_y - 0.2 * inch
        
        # Divider line
        p.setStrokeColor(colors.HexColor("#e2e8f0"))
        p.setLineWidth(1)
        p.line(1 * inch, y_position - 0.1 * inch, 7.5 * inch, y_position - 0.1 * inch)
        
        y_position -= 0.3 * inch
        form_count += 1
    
    # Final footer
    p.setFont("Helvetica-Oblique", 8)
    p.setFillColor(colors.grey)
    p.drawString(1 * inch, 0.5 * inch, f"Page {current_page} | Total Forms: {len(forms)}")
    
    p.setFont("Helvetica", 8)
    p.drawString(1 * inch, 0.3 * inch, "To request any of these forms, visit our portal and follow the request process.")
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    return buffer