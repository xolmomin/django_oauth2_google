import urllib.parse

import requests
from django.contrib.auth import logout, login
from django.contrib.auth.models import User
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import TemplateView, RedirectView

from django_oauth2_google import settings


class MainTemplateView(TemplateView):
    template_name = 'apps/main.html'


class CustomLoginView(TemplateView):
    template_name = 'apps/login.html'


class CustomLogoutView(View):
    def get(self, request, *args, **kwargs):
        logout(request)
        return redirect('main_page')


class GoogleLoginView(RedirectView):

    def get_redirect_url(self, *args, **kwargs):
        scope = "email profile"
        auth_url = (
            f"https://accounts.google.com/o/oauth2/auth?response_type=code"
            f"&client_id={settings.GOOGLE_CLIENT_ID}"
            f"&redirect_uri={urllib.parse.quote(settings.GOOGLE_REDIRECT_URI)}"
            f"&scope={urllib.parse.quote(scope)}"
        )
        return auth_url


class GoogleCallBackView(RedirectView):

    def get_redirect_url(self, *args, **kwargs):
        code = self.request.GET.get("code")

        token_data = {
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }

        token_res = requests.post("https://oauth2.googleapis.com/token", data=token_data).json()
        access_token = token_res.get("access_token")

        response = requests.get(
            "https://www.googleapis.com/oauth2/v1/userinfo",
            headers={"Authorization": f"Bearer {access_token}"}
        )

        if response.status_code != 200:
            response.raise_for_status()

        info = response.json()
        email = info["email"]
        name = info["name"]

        user, created = User.objects.get_or_create(
            username=info['id'],
            email=email,
            defaults={"first_name": name}
        )
        user.set_unusable_password()
        user.save(update_fields=['password'])
        login(self.request, user)

        return reverse_lazy('main_page')
