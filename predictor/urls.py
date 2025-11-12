from django.urls import path
from . import views
# from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView

urlpatterns = [
    path('api/plan/', views.predict_plan, name='predict_plan'),
    path('financial_form/', views.financial_form, name='financial_form'),
    path('accounts/register/', views.register, name = 'register'),
    # path('login/', auth_views.LoginView.as_view(template_name="registration/login.html"), name='login'),
    path('edit/', views.edit, name = 'edit'),
    # path('', views.home_page, name='home'),
    path('profile/', views.profile_view, name = 'profile'),
    path('home/', views.go_to_home, name='home')
]
