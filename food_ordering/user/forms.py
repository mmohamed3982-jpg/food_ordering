from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.utils.translation import gettext_lazy as _

from food_ordering.models import Order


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
