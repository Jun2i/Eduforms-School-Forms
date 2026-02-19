import os
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph
from django.core.files.base import ContentFile


def generate_form_pdf(form):
    """
    Generates a professional PDF for a form based on its details
    """
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Header
    p.setFont("Helvetica-Bold", 22)
    p.setFillColor(colors.HexColor("#4f46e5"))
    p.drawString(1 * inch, height - 1 * inch, form.name.upper())
    
    # Divider line
    p.setStrokeColor(colors.HexColor("#4f46e5"))
    p.setLineWidth(2)
    p.line(1 * inch, height - 1.2 * inch, 7.5 * inch, height - 1.2 * inch)
    
    # Form metadata
    p.setFont("Helvetica", 11)
    p.setFillColor(colors.HexColor("#475569"))
    
    y_position = height - 1.6 * inch
    
    metadata = [
        ("Form Name:", form.name),
        ("Category:", form.get_category_display()),
        ("Status:", "Active" if form.is_active else "Inactive"),
        ("File Type:", form.file_extension),
        ("Processing Time:", form.processing_time),
    ]
    
    for label, value in metadata:
        p.setFont("Helvetica-Bold", 11)
        p.drawString(1 * inch, y_position, label)
        p.setFont("Helvetica", 11)
        p.drawString(2.5 * inch, y_position, str(value))
        y_position -= 0.35 * inch
    
    # Purpose section
    if form.purpose:
        y_position -= 0.2 * inch
        p.setFont("Helvetica-Bold", 12)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.drawString(1 * inch, y_position, "Purpose:")
        y_position -= 0.3 * inch
        
        p.setFont("Helvetica", 11)
        p.setFillColor(colors.HexColor("#475569"))
        
        # Wrap text
        max_width = 6 * inch
        words = form.purpose.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + word + " "
            if p.stringWidth(test_line, "Helvetica", 11) < max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word + " "
        if current_line:
            lines.append(current_line)
        
        for line in lines[:6]:  # Max 6 lines
            p.drawString(1.2 * inch, y_position, line.strip())
            y_position -= 0.25 * inch
    
    # Description section
    if form.description:
        y_position -= 0.2 * inch
        if y_position < 2 * inch:
            p.showPage()
            y_position = height - 1 * inch
            
        p.setFont("Helvetica-Bold", 12)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.drawString(1 * inch, y_position, "Description:")
        y_position -= 0.3 * inch
        
        p.setFont("Helvetica", 11)
        p.setFillColor(colors.HexColor("#475569"))
        
        # Wrap text
        max_width = 6 * inch
        words = form.description.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + word + " "
            if p.stringWidth(test_line, "Helvetica", 11) < max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word + " "
        if current_line:
            lines.append(current_line)
        
        for line in lines[:8]:  # Max 8 lines
            p.drawString(1.2 * inch, y_position, line.strip())
            y_position -= 0.25 * inch
    
    # Requirements section
    if form.requirements:
        y_position -= 0.2 * inch
        if y_position < 2 * inch:
            p.showPage()
            y_position = height - 1 * inch
            
        p.setFont("Helvetica-Bold", 12)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.drawString(1 * inch, y_position, "Requirements:")
        y_position -= 0.3 * inch
        
        p.setFont("Helvetica", 10)
        p.setFillColor(colors.HexColor("#475569"))
        
        requirements = form.requirements.split('\n')
        for req in requirements[:10]:  # Max 10 requirements
            if req.strip():
                p.drawString(1.2 * inch, y_position, f"• {req.strip()}")
                y_position -= 0.22 * inch
    
    # Instructions section
    if form.instructions:
        y_position -= 0.2 * inch
        if y_position < 2 * inch:
            p.showPage()
            y_position = height - 1 * inch
            
        p.setFont("Helvetica-Bold", 12)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.drawString(1 * inch, y_position, "Instructions:")
        y_position -= 0.3 * inch
        
        p.setFont("Helvetica", 10)
        p.setFillColor(colors.HexColor("#475569"))
        
        instructions = form.instructions.split('\n')
        step = 1
        for instr in instructions[:10]:  # Max 10 steps
            if instr.strip():
                p.drawString(1.2 * inch, y_position, f"{step}. {instr.strip()}")
                y_position -= 0.22 * inch
                step += 1
    
    # Footer
    p.setFont("Helvetica-Oblique", 9)
    p.setFillColor(colors.HexColor("#94a3b8"))
    p.drawString(1 * inch, 0.5 * inch, "School Form Management System")
    p.drawString(width - 1.5 * inch, 0.5 * inch, "Page 1")
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    return buffer
