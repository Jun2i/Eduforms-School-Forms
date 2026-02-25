from django import template

register = template.Library()

@register.simple_tag
def get_display_id(user):
    """
    Safely returns the student roll number or username.
    Prevents RelatedObjectDoesNotExist errors.
    """
    try:
        if hasattr(user, 'student_profile') and user.student_profile and user.student_profile.roll_number:
            return user.student_profile.roll_number
    except:
        pass
    return user.username

@register.simple_tag
def get_display_name(user):
    """
    Returns the full name or username.
    """
    full_name = user.get_full_name()
    if full_name:
        return full_name
    return user.username
