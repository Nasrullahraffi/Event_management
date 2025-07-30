from django.contrib import messages
from django.contrib.auth import authenticate, logout
from django.shortcuts import redirect, render
from django.views.generic import View, TemplateView

from src.services.accounts.forms import PasswordForm


# DONE: VERIFIED
class CrossAuthView(View):

    def get(self, request):
        # 1: check if user is staff or something
        user = request.user

        if not user.is_authenticated:
            return redirect("/api/")

        if request.user.is_staff:
            return redirect('/admin/')

        messages.error(self.request,'You are not authorized to access this page')
        logout(request)
        return redirect('website:home')


class UserAccountBaseView(View):
    """ Base view for account actions like deactivation and deletion """
    form_class = PasswordForm
    template_name = None
    success_message = None
    success_url = None

    def get(self, request, *args, **kwargs):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def perform_action(self, user):
        """ Override this method in child views to perform specific actions (deactivate/delete) """
        raise NotImplementedError("Subclasses must implement perform_action method.")

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)

        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            # Validate the password
            user = authenticate(email=email, password=password)
            if user is None:
                messages.error(request, 'Enter a valid Email or Password')
                return render(request, self.template_name, {'form': form})

            # Perform the specific action (deactivate or delete)
            self.perform_action(user)

            messages.success(request, self.success_message)
            return redirect(self.success_url)  # Redirect to success page after action

        return render(request, self.template_name, {'form': form})


class DeactivateUserView(UserAccountBaseView):
    """ Deactivate user account """
    template_name = 'account/deactivate_user.html'
    success_message = 'Your account has been deactivated.'
    success_url = 'accounts:deactivate-account'  # Replace with your success URL name

    def perform_action(self, user):
        """ Deactivate the user account """
        user.is_active = False
        user.save()


class DeleteUserView(UserAccountBaseView):
    """ Delete user account """
    template_name = 'account/delete_user.html'
    success_message = 'Your account has been deleted.'
    success_url = 'accounts:delete-account'  # Replace with your success URL name

    def perform_action(self, user):
        """ Delete the user account """
        user.delete()


# DONE : VERIFIED
class InActiveView(TemplateView):
    template_name = '404.html'


""" USERS ---------------------------------------------------------------------------------------------------------- """