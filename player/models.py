from django.db import models

def cover_upload_path(instance, filename):
    return f'covers/{instance.id or "new"}_{filename}'

def audio_upload_path(instance, filename):
    return f'audio/{filename}'

class Track(models.Model):
    # Local file (optional if using remote_url)
    file = models.FileField(upload_to=audio_upload_path, blank=True, null=True)

    # Remote audio URL (optional if using file)
    remote_url = models.URLField(blank=True, null=True)

    title = models.CharField(max_length=255, blank=True, default='')
    artist = models.CharField(max_length=255, blank=True, default='')
    album = models.CharField(max_length=255, blank=True, default='')

    cover = models.ImageField(upload_to=cover_upload_path, blank=True, null=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title or self.display_name

    @property
    def display_name(self):
        if self.title:
            return self.title
        if self.file:
            return self.file.name
        if self.remote_url:
            return self.remote_url
        return "Untitled"

    @property
    def duration_mmss(self):
        s = int(self.duration_seconds or 0)
        return f"{s//60:02d}:{s%60:02d}"
