from django.urls import path

from apps.views import CustomLoginView, MainTemplateView, CustomLogoutView, GoogleLoginView, GoogleCallBackView

urlpatterns = [
    path('', MainTemplateView.as_view(), name='main_page'),
    path('login', CustomLoginView.as_view(), name='login_page'),
    path('logout', CustomLogoutView.as_view(), name='logout_page'),
    path("auth/google-login", GoogleLoginView.as_view(), name='google_login'),
    path("auth/oauth2/callback", GoogleCallBackView.as_view(), name='google_callback'),
]


# http://localhost:8000/auth/oauth2/callback
