from django.contrib import messages
from django.contrib.auth import authenticate, logout
from django.shortcuts import redirect, render
from django.views.generic import View, TemplateView

from src.services.accounts.forms import PasswordForm
