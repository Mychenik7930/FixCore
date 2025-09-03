from django.conf import settings

def debug_context(request):
    """Add debug status to template context"""
    return {
        'debug': settings.DEBUG,
    }
