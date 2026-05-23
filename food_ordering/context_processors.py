from django.utils import translation

from . import cart as cart_utils


def cart_context(request):
    return {'cart_item_count': cart_utils.cart_count(request.session)}


def language_context(request):
    lang = translation.get_language() or 'en'
    if lang and lang.startswith('ar'):
        lang = 'ar'
    else:
        lang = 'en'
    return {'current_lang': lang, 'is_rtl': lang == 'ar'}
