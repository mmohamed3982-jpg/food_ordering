from django.core.management import call_command
from django.utils import translation

from .models import Category


def get_lang(request):
    return translation.get_language() or 'en'


def ensure_sample_menu_data():
    """Load demo menu if the database is empty (first run / fresh clone)."""
    if Category.objects.exists():
        return
    call_command('seed_data', verbosity=0)


def staff_required(user):
    return user.is_authenticated and user.is_staff
