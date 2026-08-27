"""
Context Processors for Enterprise Hotel OS
Provides global brand name and active property information across all templates.
"""

def enterprise_context(request):
    active_prop = None
    if request.user.is_authenticated:
        try:
            from core_enterprise.models import Property
            active_prop = Property.objects.first()
        except Exception:
            active_prop = None

    return {
        'brand_name': 'ORBIT',
        'brand_tagline': 'AI-Native Hospitality OS',
        'current_property': active_prop,
    }
