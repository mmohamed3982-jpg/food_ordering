from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from .models import Category, Order, Product


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label=_('Email'))

    class Meta(UserCreationForm.Meta):
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label=_('Username'),
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': _('Username')}),
    )
    password = forms.CharField(
        label=_('Password'),
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': _('Password')}),
    )


class CheckoutForm(forms.Form):
    delivery_address = forms.CharField(
        label=_('Delivery Address'),
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
    )
    phone = forms.CharField(
        label=_('Phone Number'),
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    notes = forms.CharField(
        label=_('Order Notes'),
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
    )
    payment_method = forms.ChoiceField(
        label=_('Payment Method'),
        choices=Order.PaymentMethod.choices,
        widget=forms.RadioSelect(attrs={'class': 'payment-radio'}),
    )


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name_en', 'name_ar', 'slug']
        widgets = {
            'name_en': forms.TextInput(attrs={'class': 'form-control'}),
            'name_ar': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'auto-generated-if-empty'}),
        }
        help_texts = {
            'slug': _('Leave blank to auto-generate from English name.'),
        }

    def clean_slug(self):
        slug = self.cleaned_data.get('slug', '').strip()
        if not slug:
            slug = slugify(self.cleaned_data.get('name_en', ''))
        if not slug:
            raise forms.ValidationError(_('Slug is required or provide an English name.'))
        return slug


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'category', 'name_en', 'name_ar', 'description_en', 'description_ar',
            'price', 'image_url', 'is_available',
        ]
        widgets = {
            'description_en': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'description_ar': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'name_en': forms.TextInput(attrs={'class': 'form-control'}),
            'name_ar': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
