from django.views.generic import TemplateView


class HomeView(TemplateView):
    template_name = 'website/index.html'


class AboutView(TemplateView):
    template_name = 'website/about-us.html'


class ContactView(TemplateView):
    template_name = 'website/contact-us.html'


class PrivacyView(TemplateView):
    template_name = 'website/policies.html'


class TermsView(TemplateView):
    template_name = 'website/terms.html'