import io
import os
import re
import mimetypes
import requests
from urllib.parse import quote_plus

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, FileResponse, StreamingHttpResponse, Http404
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.core.files.base import ContentFile

from PIL import Image
from mutagen import File as MutagenFile
from mutagen.mp3 import MP3
from mutagen.flac import FLAC
from mutagen.mp4 import MP4

from .models import Track
from .forms import UploadForm


def index(request):
    tracks = Track.objects.order_by('-uploaded_at')
    form = UploadForm()
    return render(request, 'player/index.html', {'tracks': tracks, 'form': form})


@require_POST
def upload(request):
    # robust multi-file upload
    files = (
        request.FILES.getlist('files')
        or request.FILES.getlist('files[]')
        or ([request.FILES['files']] if 'files' in request.FILES else [])
        or ([request.FILES['file']]  if 'file'  in request.FILES else [])
    )
    for f in files:
        t = Track.objects.create(title=f.name, file=f)
        try:
            extract_metadata_and_cover(t)
        except Exception as e:
            print('[upload] metadata error:', e)
    return redirect('player:index')


def tracks_json(request):
    data = [{
        'id': t.id,
        'title': t.title,
        'artist': t.artist,
        'album': t.album,
        'file_url': reverse('player:stream', args=[t.id]),
        'cover_url': (t.cover.url if t.cover else ''),
        'duration': t.duration_mmss,
    } for t in Track.objects.order_by('uploaded_at')]
    return JsonResponse({'tracks': data})


# ---------- Range-enabled streaming for seeking ----------
def stream_track(request, pk: int):
    track = get_object_or_404(Track, pk=pk)
    if not track.file:
        raise Http404("No local file for this track.")
    path = track.file.path
    if not os.path.exists(path):
        raise Http404("Audio file not found")

    size = os.path.getsize(path)
    ctype = mimetypes.guess_type(path)[0] or 'application/octet-stream'
    range_header = request.META.get('HTTP_RANGE', '')
    m = re.match(r'bytes=(\d+)-(\d*)', range_header)

    if m:
        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else size - 1
        end = min(end, size - 1)
        length = end - start + 1

        def iter_file(fname, offset, length, chunk=8192):
            with open(fname, 'rb') as f:
                f.seek(offset)
                remaining = length
                while remaining > 0:
                    data = f.read(min(chunk, remaining))
                    if not data:
                        break
                    remaining -= len(data)
                    yield data

        resp = StreamingHttpResponse(iter_file(path, start, length), status=206, content_type=ctype)
        resp['Content-Length'] = str(length)
        resp['Content-Range'] = f'bytes {start}-{end}/{size}'
        resp['Accept-Ranges'] = 'bytes'
        return resp

    resp = FileResponse(open(path, 'rb'), content_type=ctype)
    resp['Content-Length'] = str(size)
    resp['Accept-Ranges'] = 'bytes'
    return resp


# ---------- Bollywood search (old songs via Internet Archive) ----------
def bollywood_search(request):
    """
    Full songs (Hindi/Bollywood) via Internet Archive — focused on older/filmi content.
    """
    q = (request.GET.get('q') or '').strip()
    base_query = 'mediatype:audio (subject:"bollywood" OR subject:"hindi" OR subject:"filmi" OR "film song" OR "hindustani")'
    if q:
        base_query += f' ({q})'

    try:
        search_url = (
            "https://archive.org/advancedsearch.php"
            f"?q={quote_plus(base_query)}"
            "&fl[]=identifier&fl[]=title&fl[]=creator&fl[]=year&fl[]=licenseurl"
            "&sort[]=downloads desc&rows=24&output=json"
        )
        s = requests.get(search_url, timeout=12).json()
        docs = (s.get('response', {}) or {}).get('docs', []) or []
        results = []

        for d in docs:
            identifier = d.get('identifier')
            if not identifier:
                continue

            meta = requests.get(f"https://archive.org/metadata/{identifier}", timeout=12).json()
            files = meta.get('files', []) or []

            best = None
            for ext in ('mp3', 'ogg', 'flac', 'm4a', 'wav'):
                cand = next((f for f in files if str(f.get('name','')).lower().endswith(f'.{ext}')), None)
                if cand:
                    best = cand; break
            if not best:
                continue

            fname = best.get('name')
            file_url = f"https://archive.org/download/{identifier}/{fname}"
            title = d.get('title') or fname
            artist = d.get('creator') or ''
            year = d.get('year') or ''
            licenseurl = d.get('licenseurl') or ''
            cover_url = f"https://archive.org/services/img/{identifier}"

            results.append({
                'title': title,
                'artist': artist,
                'album': str(year),
                'cover_url': cover_url,
                'file_url': file_url,
                'license': licenseurl,
                'source': 'Internet Archive (Bollywood old songs)'
            })

        return JsonResponse({'results': results})
    except Exception as e:
        print('bollywood_search error:', e)
        return JsonResponse({'results': []})


# ---------- Metadata helpers ----------
def extract_metadata_and_cover(track: Track):
    if not track.file:
        return
    try:
        mf = MutagenFile(track.file.path)
        if not mf:
            return
        if hasattr(mf, 'info') and getattr(mf.info, 'length', None):
            track.duration_seconds = int(mf.info.length)

        title = artist = album = None
        tags = getattr(mf, 'tags', {}) or {}

        if isinstance(mf, MP3):
            title  = str(tags.get('TIT2', [None])[0]) if tags.get('TIT2') else None
            artist = str(tags.get('TPE1', [None])[0]) if tags.get('TPE1') else None
            album  = str(tags.get('TALB', [None])[0]) if tags.get('TALB') else None
            for k in tags.keys():
                if str(k).startswith('APIC'):
                    _save_cover(track, tags[k].data); break

        elif isinstance(mf, FLAC):
            title  = (tags.get('TITLE')  or [None])[0]
            artist = (tags.get('ARTIST') or [None])[0]
            album  = (tags.get('ALBUM')  or [None])[0]
            if getattr(mf, 'pictures', None):
                _save_cover(track, mf.pictures[0].data)

        elif isinstance(mf, MP4):
            title  = (tags.get('\xa9nam') or [None])[0]
            artist = (tags.get('\xa9ART') or [None])[0]
            album  = (tags.get('\xa9alb') or [None])[0]
            if 'covr' in tags and tags['covr']:
                _save_cover(track, tags['covr'][0])

        if title:  track.title  = title
        if artist: track.artist = artist
        if album:  track.album  = album
        track.save()
    except Exception as e:
        print('extract_metadata_and_cover error:', e)

def _save_cover(track: Track, data: bytes):
    try:
        img = Image.open(io.BytesIO(data)).convert('RGB')
        img.thumbnail((400, 400))
        buf = io.BytesIO()
        img.save(buf, format='JPEG', quality=85)
        track.cover.save(f'{track.pk}_cover.jpg', ContentFile(buf.getvalue()), save=True)
    except Exception as e:
        print('cover save error:', e)
