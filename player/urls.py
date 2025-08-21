from django.urls import path
from . import views

app_name = 'player'

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload, name='upload'),
    path('api/tracks/', views.tracks_json, name='tracks_json'),

    # Range-enabled streaming for local uploads
    path('stream/<int:pk>/', views.stream_track, name='stream'),

    # Bollywood (old songs) search only
    path('api/bollywood_search/', views.bollywood_search, name='bollywood_search'),
]
