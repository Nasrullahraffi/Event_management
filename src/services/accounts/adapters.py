
from allauth.account.adapter import DefaultAccountAdapter
from django.shortcuts import resolve_url
from django.urls import reverse
from django.http import HttpResponseRedirect
from src.services.accounts.models import UserType
from src.services.events.models import Organizer


class MyAccountAdapter(DefaultAccountAdapter):

    def get_signup_redirect_url(self, request):
        return resolve_url('account_set_password')

    def get_login_redirect_url(self, request):
        # Check if the user has a usable password
        user = request.user
        if user.is_authenticated and user.has_usable_password():
            return resolve_url('/')

        else:
            return resolve_url('account_set_password')


    def respond_user_authenticated(self, request, user):
        """
        Called when a user is authenticated successfully.
        """
        # Redirect based on whether the user has a usable password
        if user.has_usable_password():
            return HttpResponseRedirect(reverse('account_set_password'))
        else:
            return HttpResponseRedirect(reverse('/'))
    
    def save_user(self, request, user, form, commit=True):
        user = super().save_user(request, user, form, commit=False)

        # pull role from request data (Flutter sends role)
        user_type = request.data.get("user_type", UserType.USER)
        if user_type not in [UserType.ORGANIZER, UserType.USER]:
            user_type = UserType.USER
        user.user_type = user_type

        if commit:
            user.save()

        # auto-create Organizer profile if needed
        if user.user_type == UserType.ORGANIZER and not hasattr(user, "organizer_profile"):
            Organizer.objects.create(user=user, org_name=user.username or user.email.split("@")[0])

        return user