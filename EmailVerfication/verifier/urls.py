from django.urls import path
from verifier import views  

urlpatterns = [
    path('email_verf/', views.email_verf, name="email_verf"),
    path('verify/', views.verify_code, name="verify_code")
]