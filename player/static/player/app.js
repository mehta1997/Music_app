// ===== DOM =====
const audio = document.getElementById('audio');
const playBtn = document.getElementById('playBtn');
const prevBtn = document.getElementById('prevBtn');
const nextBtn = document.getElementById('nextBtn');
const stopBtn = document.getElementById('stopBtn');
const shuffleBtn = document.getElementById('shuffleBtn');
const repeatBtn = document.getElementById('repeatBtn');
const volume = document.getElementById('volume');

const progressBar = document.getElementById('progressBar');
const progressFill = document.getElementById('progressFill');
const timeCurrent = document.getElementById('timeCurrent');
const timeTotal = document.getElementById('timeTotal');

const titleEl = document.getElementById('title');
const artistEl = document.getElementById('artist');
const albumEl = document.getElementById('album');
const coverEl = document.getElementById('cover');
const statusEl = document.getElementById('status');

const playIcon = document.getElementById('playIcon');
const pauseIcon = document.getElementById('pauseIcon');

const searchInput = document.getElementById('searchInput');

// Bollywood search DOM
const bollyInput = document.getElementById('bollySearchInput');
const bollyBtn = document.getElementById('bollySearchBtn');
const bollyResults = document.getElementById('bollyResults');

// Build playlist from DOM
const rowEls = Array.from(document.querySelectorAll('.track-row'));
let playlist = rowEls.map(el => ({
  file: el.dataset.file,
  title: el.dataset.title || '',
  artist: el.dataset.artist || '',
  album: el.dataset.album || '',
  cover: el.dataset.cover || '',
  el
}));

let current = -1;
let isShuffle = false;
let isRepeat = false;

// ===== Helpers =====
function formatTime(sec) {
  if (sec == null || !isFinite(sec)) return '00:00';
  sec = Math.floor(sec);
  return String(Math.floor(sec / 60)).padStart(2, '0') + ':' + String(sec % 60).padStart(2, '0');
}
function setNowPlaying(t) {
  titleEl.textContent = t.title || 'Unknown Title';
  artistEl.textContent = t.artist || 'Unknown Artist';
  albumEl.textContent = t.album || '';
  if (t.cover) {
    coverEl.innerHTML = `<img src="${t.cover}" class="w-28 h-28 rounded-xl object-cover"/>`;
  } else {
    coverEl.textContent = '♪';
  }
}
function load(i) {
  if (i < 0 || i >= playlist.length) return;
  current = i;
  const t = playlist[i];
  audio.src = t.file;
  setNowPlaying(t);
  statusEl.textContent = 'Ready';
}
function loadFromData(item) {
  audio.src = item.file_url;
  setNowPlaying({ title: item.title, artist: item.artist, album: item.album, cover: item.cover_url });
  statusEl.textContent = item.source || 'Ready';
}
function play() {
  if (!audio.src && playlist.length) load(0);
  audio.play().catch(err => {
    console.error('play() failed:', err);
    alert('Could not start playback. Check console for details.');
  });
}
function pause() { audio.pause(); }
function stop() { audio.pause(); audio.currentTime = 0; }

// ===== Controls =====
playBtn.addEventListener('click', () => (audio.paused ? play() : pause()));
stopBtn.addEventListener('click', stop);
prevBtn.addEventListener('click', () => {
  if (!playlist.length) return;
  const i = isShuffle ? Math.floor(Math.random() * playlist.length) : (current - 1 + playlist.length) % playlist.length;
  load(i); play();
});
nextBtn.addEventListener('click', () => {
  if (!playlist.length) return;
  const i = isShuffle ? Math.floor(Math.random() * playlist.length) : (current + 1) % playlist.length;
  load(i); play();
});
shuffleBtn.addEventListener('click', () => {
  isShuffle = !isShuffle;
  shuffleBtn.classList.toggle('bg-sky-600', isShuffle);
  shuffleBtn.classList.toggle('text-white', isShuffle);
});
repeatBtn.addEventListener('click', () => {
  isRepeat = !isRepeat;
  repeatBtn.classList.toggle('bg-sky-600', isRepeat);
  repeatBtn.classList.toggle('text-white', isRepeat);
});
volume.addEventListener('input', () => { audio.volume = parseFloat(volume.value); });

// ===== Audio events =====
audio.addEventListener('play', () => {
  statusEl.textContent = '♪ Now Playing';
  playIcon.classList.add('hidden'); pauseIcon.classList.remove('hidden');
});
audio.addEventListener('pause', () => {
  statusEl.textContent = 'Paused';
  pauseIcon.classList.add('hidden'); playIcon.classList.remove('hidden');
});
audio.addEventListener('loadedmetadata', () => {
  timeTotal.textContent = formatTime(audio.duration);
});
audio.addEventListener('timeupdate', () => {
  timeCurrent.textContent = formatTime(audio.currentTime);
  const pct = audio.duration ? (audio.currentTime / audio.duration) * 100 : 0;
  progressFill.style.width = `${pct}%`;
});
audio.addEventListener('ended', () => {
  if (isRepeat) { play(); return; }
  nextBtn.click();
});
audio.addEventListener('error', () => {
  const err = audio.error;
  const map = {1:'aborted',2:'network',3:'decode',4:'src not supported'};
  console.error('Audio error:', err ? map[err.code] || err.code : 'unknown', 'src=', audio.src);
});

// ===== Seeking (click + drag) =====
let isScrubbing = false;
function pctFromEvent(e, el) {
  const rect = el.getBoundingClientRect();
  const clientX = (e.touches && e.touches[0] ? e.touches[0].clientX : e.clientX);
  let x = clientX - rect.left;
  x = Math.max(0, Math.min(rect.width, x));
  return rect.width ? x / rect.width : 0;
}
function seekToPct(pct) {
  if (!isFinite(audio.duration) || audio.duration <= 0) return;
  const newTime = Math.max(0, Math.min(audio.duration * pct, audio.duration));
  if (typeof audio.fastSeek === 'function') { try { audio.fastSeek(newTime); } catch { audio.currentTime = newTime; } }
  else { audio.currentTime = newTime; }
  timeCurrent.textContent = formatTime(newTime);
  progressFill.style.width = `${pct * 100}%`;
}
function seekWhenReady(pct) {
  if (audio.readyState < 1 || !isFinite(audio.duration)) {
    const once = () => { audio.removeEventListener('loadedmetadata', once); seekToPct(pct); };
    audio.addEventListener('loadedmetadata', once);
    return;
  }
  seekToPct(pct);
}
function handleScrub(e) { e.preventDefault(); seekWhenReady(pctFromEvent(e, progressBar)); }
progressBar.addEventListener('click', handleScrub);
progressBar.addEventListener('mousedown', e => { isScrubbing = true; handleScrub(e); });
window.addEventListener('mousemove', e => { if (isScrubbing) handleScrub(e); });
window.addEventListener('mouseup',   () => { isScrubbing = false; });
progressBar.addEventListener('touchstart', e => { isScrubbing = true; handleScrub(e); }, { passive: false });
window.addEventListener('touchmove',  e => { if (isScrubbing) handleScrub(e); }, { passive: false });
window.addEventListener('touchend',   () => { isScrubbing = false; });

// ===== Playlist click (local uploads) =====
document.getElementById('trackList').addEventListener('click', (e) => {
  const btn = e.target.closest('.track-row');
  if (!btn) return;
  e.preventDefault();
  const idx = rowEls.indexOf(btn);
  if (idx >= 0) { load(idx); play(); }
});

// ===== Local title-only search =====
function filterByTitle(q) {
  const n = (q || '').toLowerCase();
  const matches = [];
  playlist.forEach((t, i) => {
    const hit = n === '' || t.title.toLowerCase().includes(n);
    t.el.style.display = hit ? '' : 'none';
    if (hit) matches.push(i);
  });
  return matches;
}
if (searchInput) {
  searchInput.addEventListener('input', () => { filterByTitle(searchInput.value); });
  searchInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      const matches = filterByTitle(searchInput.value);
      if (matches.length) { load(matches[0]); play(); }
    } else if (e.key === 'Escape') {
      searchInput.value = ''; filterByTitle('');
    }
  });
}

// ===== Bollywood (old songs) search =====
async function doBollySearch(q) {
  const query = (typeof q === 'string' ? q : (bollyInput.value || '')).trim();
  if (!query) { bollyResults.innerHTML = ''; return; }
  try {
    const resp = await fetch(`/api/bollywood_search/?q=${encodeURIComponent(query)}`);
    const data = await resp.json();
    const rows = (data.results || []).map(r => {
      const cover = r.cover_url
        ? `<img src="${r.cover_url}" class="w-12 h-12 rounded-lg object-cover bg-[#21262D]">`
        : `<div class="w-12 h-12 rounded-lg bg-[#21262D] flex items-center justify-center text-slate-400">♪</div>`;
      const license = r.license ? `<div class="text-[10px] text-slate-500 mt-0.5">License: ${r.license}</div>` : '';
      return `
        <button type="button" class="track-row bolly-result"
                data-file="${r.file_url}"
                data-title="${r.title || ''}"
                data-artist="${r.artist || ''}"
                data-album="${r.album || ''}"
                data-cover="${r.cover_url || ''}">
          ${cover}
          <div class="flex-1 text-left">
            <div class="font-medium truncate">${r.title || ''}</div>
            <div class="text-sm text-slate-400 truncate">${r.artist || ''}</div>
            ${license}
          </div>
          <div class="text-xs text-slate-500">full</div>
        </button>`;
    }).join('') || `<div class="text-slate-500">No results found.</div>`;
    bollyResults.innerHTML = rows;
  } catch (e) {
    console.error('Bollywood search error', e);
    bollyResults.innerHTML = `<div class="text-slate-500">Search failed.</div>`;
  }
}

bollyBtn?.addEventListener('click', () => doBollySearch());
bollyInput?.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') { e.preventDefault(); doBollySearch(); }
});

// Preset chips → fill input and search immediately
document.querySelectorAll('.bolly-chip').forEach(chip => {
  chip.addEventListener('click', (e) => {
    e.preventDefault();
    const term = chip.dataset.term || chip.textContent.trim();
    bollyInput.value = term;
    doBollySearch(term);
    bollyInput.focus();
    const len = term.length;
    try { bollyInput.setSelectionRange(len, len); } catch {}
  });
});

// Click Bollywood result → play immediately
bollyResults?.addEventListener('click', (e) => {
  const btn = e.target.closest('.bolly-result');
  if (!btn) return;
  e.preventDefault();
  const item = {
    file_url: btn.dataset.file,
    title: btn.dataset.title,
    artist: btn.dataset.artist,
    album: btn.dataset.album,
    cover_url: btn.dataset.cover,
    source: 'Internet Archive (Bollywood old songs)'
  };
  loadFromData(item);
  play();
});

// Spacebar guard: don't toggle playback while typing in inputs
function isTyping() {
  const a = document.activeElement;
  if (!a) return false;
  const tag = (a.tagName || '').toUpperCase();
  return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || a.isContentEditable;
}
document.addEventListener('keydown', (e) => {
  if (e.code === 'Space') {
    if (isTyping()) return;
    e.preventDefault();
    playBtn.click();
  }
});
