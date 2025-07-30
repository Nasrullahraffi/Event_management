from crispy_forms.layout import Div
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from django.forms import ModelForm

from .models import User


class Row(Div):
    css_class = "row"


# DONE : VERIFIED
class UserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            'profile_image', 'first_name', 'last_name', 'email', 'username', 'is_active', 'is_staff', 'is_superuser'
        ]


# DONE : VERIFIED
class UserProfileForm(ModelForm):
    class Meta:
        model = User
        fields = [
            'profile_image', 'first_name', 'last_name', 'is_active'
        ]


# DONE : VERIFIED
class StaffUserProfileForm(ModelForm):
    class Meta:
        model = User
        fields = [
            'profile_image', 'first_name', 'last_name', 'is_active', 'is_staff', 'is_superuser'
        ]


class GroupForm(ModelForm):
    class Meta:
        model = Group
        fields = "__all__"


class PasswordForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput)
    password = forms.CharField(widget=forms.PasswordInput)