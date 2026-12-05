from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views
from django.conf import settings
urlpatterns=[path('',LoginView.as_view(template_name='posts/login.html'),name='login'),path('sair/',LogoutView.as_view(),name='logout'),path('menu/',views.menu,name='menu'),path('novo-post/',views.novo_post,name='novo_post'),path('legenda/',views.legenda,name='legenda'),path('calendario/',views.calendario,name='calendario'),path('publicacao/<int:pk>/publicada/',views.publicada,name='publicada'),path('foto/<int:pk>/',views.foto,name='foto'),path('contraste/',views.contraste,name='contraste'),path('health/',views.health,name='health')]
urlpatterns.append(path('demo/',views.demo,name='demo'))
