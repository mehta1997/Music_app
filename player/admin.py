
from django.contrib import admin
from .models import Track

@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ('title','artist','album','duration_mmss','uploaded_at')
    search_fields = ('title','artist','album')
