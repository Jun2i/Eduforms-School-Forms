import os
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from RequestForms.models import Form
from RequestForms.pdf_utils import generate_form_pdf


class Command(BaseCommand):
    help = 'Generate PDF files for all forms'

    def handle(self, *args, **options):
        forms = Form.objects.all()
        
        if not forms.exists():
            self.stdout.write(self.style.WARNING('No forms found in database.'))
            return
        
        self.stdout.write(self.style.SUCCESS('Generating PDFs for all forms...\n'))
        
        for form in forms:
            try:
                self.stdout.write(f'Processing: {form.name}... ', ending='')
                
                # Generate PDF
                pdf_buffer = generate_form_pdf(form)
                pdf_content = pdf_buffer.getvalue()
                
                # Create filename
                form_slug = form.name.lower().replace(' ', '_')
                filename = f'forms/{form_slug}_{form.pk}.pdf'
                
                # Save to model
                form.document.save(
                    filename,
                    ContentFile(pdf_content),
                    save=True
                )
                
                file_size = len(pdf_content)
                self.stdout.write(
                    self.style.SUCCESS(f'✓ ({file_size} bytes)')
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'✗ Error: {str(e)}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Successfully generated PDFs for {forms.count()} form(s)')
        )
