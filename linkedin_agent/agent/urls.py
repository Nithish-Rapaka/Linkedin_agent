from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('linkedin/login/', views.linkedin_login, name='linkedin_login'),
    path('link/linkedin/callback', views.linkedin_callback, name='linkedin_callback'),
    path('content/', views.content_page, name='content'),
    path('post/', views.post_to_linkedin, name='post'),
]
