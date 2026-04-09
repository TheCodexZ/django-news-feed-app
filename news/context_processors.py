from .models import Category

def site_context(request):
    return {
        'all_categories': Category.objects.all().order_by('name'),
        'site_name': 'getUpdated',
    }
