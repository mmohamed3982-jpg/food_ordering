from django.urls import include, path
from django.views.i18n import set_language

app_name = 'food_ordering'

urlpatterns = [
    path('set-language/', set_language, name='set_language'),
    path('dashboard/', include('food_ordering.admin.urls')),
    path('', include('food_ordering.user.urls')),
]
