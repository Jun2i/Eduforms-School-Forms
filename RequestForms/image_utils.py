"""
Image validation and processing utilities for profile pictures
"""
import os
import mimetypes
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile


class ImageValidationError(ValidationError):
    """Custom exception for image validation errors"""
    pass


def validate_profile_picture(uploaded_file, max_size=2*1024*1024, allowed_formats=None):
    """
    Validate a profile picture file.
    
    Args:
        uploaded_file: The uploaded file object
        max_size: Maximum file size in bytes (default: 2MB)
        allowed_formats: List of allowed MIME types (default: JPEG and PNG only)
    
    Returns:
        dict: {
            'valid': bool,
            'error': str or None,
            'size_mb': float,
            'mime_type': str,
            'extension': str
        }
    """
    if allowed_formats is None:
        allowed_formats = ['image/jpeg', 'image/png']
    
    result = {
        'valid': False,
        'error': None,
        'size_mb': 0,
        'mime_type': None,
        'extension': None
    }
    
    if not uploaded_file:
        result['error'] = 'No file provided'
        return result
    
    # Check file size
    file_size = uploaded_file.size
    result['size_mb'] = round(file_size / (1024 * 1024), 2)
    
    if file_size > max_size:
        max_size_mb = max_size / (1024 * 1024)
        result['error'] = f'File too large. Maximum size is {max_size_mb}MB (Your file: {result["size_mb"]}MB)'
        return result
    
    # Get mime type
    mime_type = uploaded_file.content_type
    if not mime_type:
        # Fallback to guessing from filename
        mime_type, _ = mimetypes.guess_type(uploaded_file.name)
    
    result['mime_type'] = mime_type
    
    # Check mime type
    if mime_type not in allowed_formats:
        result['error'] = f'Invalid file format. Allowed formats: {", ".join(allowed_formats)}'
        return result
    
    # Check file extension
    _, ext = os.path.splitext(uploaded_file.name)
    ext = ext.lower()
    result['extension'] = ext
    
    allowed_extensions = ['.jpg', '.jpeg', '.png']
    if ext not in allowed_extensions:
        result['error'] = f'Invalid file extension. Allowed: {", ".join(allowed_extensions)}'
        return result
    
    # All checks passed
    result['valid'] = True
    return result


def sanitize_image_filename(filename):
    """
    Sanitize an image filename to prevent directory traversal and other attacks.
    
    Args:
        filename: Original filename
    
    Returns:
        str: Sanitized filename
    """
    import uuid
    import time
    
    # Get the file extension
    _, ext = os.path.splitext(filename)
    ext = ext.lower()
    
    # Only allow certain extensions
    if ext not in ['.jpg', '.jpeg', '.png']:
        ext = '.jpg'
    
    # Generate a unique filename with timestamp and UUID
    timestamp = int(time.time() * 1000)  # milliseconds
    unique_id = uuid.uuid4().hex[:8]
    
    sanitized_filename = f"profile_{timestamp}_{unique_id}{ext}"
    
    return sanitized_filename


def get_image_dimensions(uploaded_file):
    """
    Get image dimensions without loading the entire file into memory.
    
    Args:
        uploaded_file: The uploaded file object
    
    Returns:
        tuple: (width, height) or (None, None) if unable to determine
    """
    try:
        from PIL import Image
        from io import BytesIO
        
        # Reset file pointer
        uploaded_file.seek(0)
        
        # Open image with PIL
        img = Image.open(uploaded_file)
        dimensions = img.size
        
        # Reset file pointer again for later use
        uploaded_file.seek(0)
        
        return dimensions
    except Exception as e:
        print(f"Error getting image dimensions: {str(e)}")
        return None, None


def validate_image_dimensions(uploaded_file, min_width=100, min_height=100, max_width=4000, max_height=4000):
    """
    Validate image dimensions.
    
    Args:
        uploaded_file: The uploaded file object
        min_width: Minimum width in pixels
        min_height: Minimum height in pixels
        max_width: Maximum width in pixels
        max_height: Maximum height in pixels
    
    Returns:
        dict: {
            'valid': bool,
            'error': str or None,
            'width': int,
            'height': int
        }
    """
    result = {
        'valid': False,
        'error': None,
        'width': None,
        'height': None
    }
    
    width, height = get_image_dimensions(uploaded_file)
    
    if width is None or height is None:
        result['error'] = 'Unable to determine image dimensions'
        return result
    
    result['width'] = width
    result['height'] = height
    
    if width < min_width or height < min_height:
        result['error'] = f'Image is too small. Minimum: {min_width}x{min_height}px (Your image: {width}x{height}px)'
        return result
    
    if width > max_width or height > max_height:
        result['error'] = f'Image is too large. Maximum: {max_width}x{max_height}px (Your image: {width}x{height}px)'
        return result
    
    result['valid'] = True
    return result


def process_profile_picture(uploaded_file, target_size=(400, 400)):
    """
    Process and optimize a profile picture.
    
    Args:
        uploaded_file: The uploaded file object
        target_size: Target size for the image (width, height)
    
    Returns:
        BytesIO: Processed image as BytesIO object
    """
    try:
        from PIL import Image
        from io import BytesIO
        
        # Open image
        uploaded_file.seek(0)
        img = Image.open(uploaded_file)
        
        # Convert RGBA to RGB if necessary
        if img.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
            img = background
        
        # Resize image to target size while maintaining aspect ratio
        img.thumbnail(target_size, Image.Resampling.LANCZOS)
        
        # Create a new image with the target size and paste the resized image
        new_img = Image.new('RGB', target_size, (255, 255, 255))
        
        # Calculate position to center the image
        offset_x = (target_size[0] - img.size[0]) // 2
        offset_y = (target_size[1] - img.size[1]) // 2
        new_img.paste(img, (offset_x, offset_y))
        
        # Save the image to BytesIO with optimization
        output = BytesIO()
        new_img.save(output, format='JPEG', quality=85, optimize=True)
        output.seek(0)
        
        return output
    
    except Exception as e:
        print(f"Error processing profile picture: {str(e)}")
        return None


# Validation configuration
PROFILE_PICTURE_CONFIG = {
    'max_size': 2 * 1024 * 1024,  # 2MB
    'min_width': 100,  # pixels
    'min_height': 100,  # pixels
    'max_width': 4000,  # pixels
    'max_height': 4000,  # pixels
    'target_size': (400, 400),  # for processing
    'allowed_formats': ['image/jpeg', 'image/png'],
}
