from django import forms

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class UploadForm(forms.Form):
    files = forms.FileField(
        widget=MultipleFileInput(attrs={"multiple": True}),
        required=False
    )

class UrlForm(forms.Form):
    url = forms.URLField(
        label="Audio URL",
        widget=forms.URLInput(attrs={"placeholder": "https://example.com/track.mp3"})
    )
    title = forms.CharField(label="Title", required=False)
    artist = forms.CharField(label="Artist", required=False)
    album = forms.CharField(label="Album", required=False)
    cover = forms.ImageField(
        label="Cover Image",
        required=False,
        help_text="Optional cover image for the track"
    )