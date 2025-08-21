import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font
import pygame
import os
import threading
import time
from pathlib import Path
import random
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import io
import math
from mutagen import File
from mutagen.id3 import ID3, APIC
from mutagen.mp3 import MP3
from mutagen.flac import FLAC
from mutagen.mp4 import MP4

class BeautifulMusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ Beautiful Music Player ✨")
        self.root.geometry("1000x700")
        self.root.configure(bg='#0D1117')
        self.root.resizable(False, False)
        
        # Modern color palette
        self.colors = {
            'bg_primary': '#0D1117',
            'bg_secondary': '#161B22',
            'bg_tertiary': '#21262D',
            'accent': '#58A6FF',
            'accent_hover': '#1F6FEB',
            'text_primary': '#F0F6FC',
            'text_secondary': '#8B949E',
            'gradient_start': '#FF6B6B',
            'gradient_end': '#4ECDC4',
            'success': '#3FB950',
            'warning': '#D29922',
            'error': '#F85149'
        }
        
        # Initialize pygame mixer
        pygame.mixer.init()
        
        # Variables
        self.current_song = None
        self.playlist = []
        self.current_index = -1
        self.is_playing = False
        self.is_paused = False
        self.position = 0
        self.volume = 0.7
        self.shuffle = False
        self.repeat = False
        self.animation_frame = 0
        
        # Create custom fonts
        self.setup_fonts()
        
        # Create GUI
        self.create_beautiful_gui()
        
        # Start the update thread
        self.update_thread = threading.Thread(target=self.update_progress, daemon=True)
        self.update_thread.start()
        
        # Start animation thread
        self.animation_thread = threading.Thread(target=self.animate_ui, daemon=True)
        self.animation_thread.start()
    
    def setup_fonts(self):
        """Setup custom fonts for the application"""
        try:
            self.title_font = font.Font(family="Segoe UI", size=28, weight="bold")
            self.heading_font = font.Font(family="Segoe UI", size=16, weight="bold")
            self.body_font = font.Font(family="Segoe UI", size=12)
            self.small_font = font.Font(family="Segoe UI", size=10)
        except:
            # Fallback fonts if Segoe UI is not available
            self.title_font = font.Font(family="Arial", size=28, weight="bold")
            self.heading_font = font.Font(family="Arial", size=16, weight="bold")
            self.body_font = font.Font(family="Arial", size=12)
            self.small_font = font.Font(family="Arial", size=10)
    
    def create_gradient_button(self, parent, text, command, width=120, height=40):
        """Create a beautiful gradient button"""
        # Create a canvas for the button
        canvas = tk.Canvas(parent, width=width, height=height, 
                          highlightthickness=0, relief='flat')
        
        # Create gradient background
        img = Image.new('RGB', (width, height), color='red')
        draw = ImageDraw.Draw(img)
        
        # Draw gradient
        for i in range(height):
            r = int(255 * (1 - i/height) + 76 * (i/height))
            g = int(107 * (1 - i/height) + 201 * (i/height))
            b = int(107 * (1 - i/height) + 196 * (i/height))
            draw.line([(0, i), (width, i)], fill=(r, g, b))
        
        # Add rounded corners
        mask = Image.new('L', (width, height), 0)
        draw_mask = ImageDraw.Draw(mask)
        draw_mask.rounded_rectangle([(0, 0), (width, height)], radius=10, fill=255)
        
        # Apply mask
        img.putalpha(mask)
        
        # Convert to PhotoImage
        photo = ImageTk.PhotoImage(img)
        
        # Create the button on canvas
        canvas.create_image(width//2, height//2, image=photo)
        canvas.create_text(width//2, height//2, text=text, 
                          fill='white', font=self.body_font)
        
        # Store reference to prevent garbage collection
        canvas.image = photo
        
        # Bind click event
        canvas.bind('<Button-1>', lambda e: command())
        
        return canvas
    
    def create_circular_progress(self, parent, size=100):
        """Create a beautiful circular progress indicator"""
        canvas = tk.Canvas(parent, width=size, height=size, 
                          bg=self.colors['bg_primary'], highlightthickness=0)
        
        # Draw outer circle
        canvas.create_oval(10, 10, size-10, size-10, 
                          outline=self.colors['bg_tertiary'], width=3)
        
        return canvas
    
    def animate_ui(self):
        """Create smooth animations for the UI"""
        while True:
            try:
                self.animation_frame = (self.animation_frame + 1) % 360
                
                # Animate playing indicator if music is playing
                if hasattr(self, 'playing_indicator') and self.is_playing:
                    self.root.after(0, self.update_playing_animation)
                
                time.sleep(0.05)  # 20 FPS
            except:
                break
    
    def update_playing_animation(self):
        """Update the playing animation"""
        if hasattr(self, 'playing_indicator'):
            # Create pulsing effect
            scale = 1 + 0.1 * math.sin(self.animation_frame * 0.1)
            # This would update the visual indicator
    
    def create_beautiful_gui(self):
        """Create the stunning modern GUI"""
        # Create main container with padding
        main_container = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header section with gradient background
        header_frame = tk.Frame(main_container, bg=self.colors['bg_secondary'], height=120)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # App title with beautiful styling
        title_frame = tk.Frame(header_frame, bg=self.colors['bg_secondary'])
        title_frame.pack(expand=True, fill=tk.BOTH)
        
        title_label = tk.Label(title_frame, text="🎵 Beautiful Music Player", 
                              font=self.title_font, 
                              bg=self.colors['bg_secondary'], 
                              fg=self.colors['text_primary'])
        title_label.pack(pady=20)
        
        subtitle_label = tk.Label(title_frame, text="Experience music like never before", 
                                 font=self.body_font, 
                                 bg=self.colors['bg_secondary'], 
                                 fg=self.colors['text_secondary'])
        subtitle_label.pack()
        
        # Current song display with beautiful card design including album art
        song_card = tk.Frame(main_container, bg=self.colors['bg_secondary'], height=150)
        song_card.pack(fill=tk.X, pady=(0, 20))
        song_card.pack_propagate(False)
        
        # Song info with album art
        song_info_frame = tk.Frame(song_card, bg=self.colors['bg_secondary'])
        song_info_frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=15)
        
        # Album art display
        self.album_art_frame = tk.Frame(song_info_frame, bg=self.colors['bg_tertiary'], 
                                       width=120, height=120)
        self.album_art_frame.pack(side=tk.LEFT, padx=(0, 20))
        self.album_art_frame.pack_propagate(False)
        
        # Default album art (music note)
        self.album_art_label = tk.Label(self.album_art_frame, text="♪", 
                                       font=font.Font(size=48), 
                                       bg=self.colors['bg_tertiary'], 
                                       fg=self.colors['text_secondary'])
        self.album_art_label.pack(expand=True)
        
        # Song details frame
        song_details_frame = tk.Frame(song_info_frame, bg=self.colors['bg_secondary'])
        song_details_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Playing indicator (animated)
        indicator_frame = tk.Frame(song_details_frame, bg=self.colors['bg_secondary'])
        indicator_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.playing_indicator = tk.Label(indicator_frame, text="🎵", 
                                         font=font.Font(size=16), 
                                         bg=self.colors['bg_secondary'], 
                                         fg=self.colors['accent'])
        self.playing_indicator.pack(side=tk.LEFT)
        
        self.status_label = tk.Label(indicator_frame, text="Ready to play", 
                                    font=self.small_font, 
                                    bg=self.colors['bg_secondary'], 
                                    fg=self.colors['text_secondary'])
        self.status_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Song title
        self.current_song_label = tk.Label(song_details_frame, text="No song selected", 
                                          font=self.heading_font, 
                                          bg=self.colors['bg_secondary'], 
                                          fg=self.colors['text_primary'],
                                          anchor='w')
        self.current_song_label.pack(fill=tk.X, pady=(5, 0))
        
        # Artist and album info
        self.artist_label = tk.Label(song_details_frame, text="Unknown Artist", 
                                    font=self.body_font, 
                                    bg=self.colors['bg_secondary'], 
                                    fg=self.colors['text_secondary'],
                                    anchor='w')
        self.artist_label.pack(fill=tk.X)
        
        self.album_label = tk.Label(song_details_frame, text="Unknown Album", 
                                   font=self.small_font, 
                                   bg=self.colors['bg_secondary'], 
                                   fg=self.colors['text_secondary'],
                                   anchor='w')
        self.album_label.pack(fill=tk.X)
        
        # Progress section with modern design
        progress_card = tk.Frame(main_container, bg=self.colors['bg_secondary'], height=80)
        progress_card.pack(fill=tk.X, pady=(0, 20))
        progress_card.pack_propagate(False)
        
        progress_content = tk.Frame(progress_card, bg=self.colors['bg_secondary'])
        progress_content.pack(expand=True, fill=tk.BOTH, padx=20, pady=15)
        
        # Time labels
        time_frame = tk.Frame(progress_content, bg=self.colors['bg_secondary'])
        time_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.time_current = tk.Label(time_frame, text="00:00", 
                                    font=self.small_font, 
                                    bg=self.colors['bg_secondary'], 
                                    fg=self.colors['text_secondary'])
        self.time_current.pack(side=tk.LEFT)
        
        self.time_total = tk.Label(time_frame, text="00:00", 
                                  font=self.small_font, 
                                  bg=self.colors['bg_secondary'], 
                                  fg=self.colors['text_secondary'])
        self.time_total.pack(side=tk.RIGHT)
        
        # Beautiful progress bar with seeking capability
        progress_bg = tk.Frame(progress_content, bg=self.colors['bg_tertiary'], height=8)
        progress_bg.pack(fill=tk.X)
        
        self.progress_canvas = tk.Canvas(progress_bg, height=8, 
                                        bg=self.colors['bg_tertiary'], 
                                        highlightthickness=0, cursor='hand2')
        self.progress_canvas.pack(fill=tk.X)
        
        # Bind click event for seeking
        self.progress_canvas.bind('<Button-1>', self.seek_music)
        
        # Control panel with stunning buttons - much larger height for full visibility
        control_card = tk.Frame(main_container, bg=self.colors['bg_secondary'], height=140)
        control_card.pack(fill=tk.X, pady=(0, 20))
        control_card.pack_propagate(False)
        
        control_content = tk.Frame(control_card, bg=self.colors['bg_secondary'])
        control_content.pack(expand=True)
        
        # Main control buttons with better spacing
        main_controls = tk.Frame(control_content, bg=self.colors['bg_secondary'])
        main_controls.pack(pady=(12, 8))
        
        # Create beautiful circular buttons with enhanced styling
        self.prev_btn = self.create_circular_button(main_controls, "⏮️", self.previous_song, 50, False)
        self.prev_btn.pack(side=tk.LEFT, padx=10)
        
        self.play_btn = self.create_circular_button(main_controls, "▶️", self.toggle_play_pause, 70, True)
        self.play_btn.pack(side=tk.LEFT, padx=15)
        
        self.stop_btn = self.create_circular_button(main_controls, "⏹️", self.stop_music, 50, False)
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        self.next_btn = self.create_circular_button(main_controls, "⏭️", self.next_song, 50, False)
        self.next_btn.pack(side=tk.LEFT, padx=10)
        
        # Secondary controls - single row with everything aligned
        secondary_controls = tk.Frame(control_content, bg=self.colors['bg_secondary'])
        secondary_controls.pack(pady=(8, 15))
        
        # Volume control with icon
        volume_frame = tk.Frame(secondary_controls, bg=self.colors['bg_secondary'])
        volume_frame.pack(side=tk.LEFT, padx=15)
        
        tk.Label(volume_frame, text="🔊", font=font.Font(size=16), 
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).pack(side=tk.LEFT)
        
        self.volume_scale = tk.Scale(volume_frame, from_=0, to=100, orient=tk.HORIZONTAL,
                                    command=self.change_volume, length=120,
                                    bg=self.colors['bg_secondary'], 
                                    fg=self.colors['text_primary'],
                                    highlightthickness=0, 
                                    troughcolor=self.colors['bg_tertiary'],
                                    activebackground=self.colors['accent'])
        self.volume_scale.set(70)
        self.volume_scale.pack(side=tk.LEFT, padx=(10, 0))
        
        # Shuffle and repeat toggles - moved closer to center
        toggle_frame = tk.Frame(secondary_controls, bg=self.colors['bg_secondary'])
        toggle_frame.pack(side=tk.RIGHT, padx=15)
        
        self.shuffle_btn = self.create_toggle_button(toggle_frame, "🔀", self.toggle_shuffle)
        self.shuffle_btn.pack(side=tk.LEFT, padx=8)
        
        self.repeat_btn = self.create_toggle_button(toggle_frame, "🔁", self.toggle_repeat)
        self.repeat_btn.pack(side=tk.LEFT, padx=8)
        
        # File management with modern buttons
        file_card = tk.Frame(main_container, bg=self.colors['bg_secondary'], height=80)
        file_card.pack(fill=tk.X, pady=(0, 20))
        file_card.pack_propagate(False)
        
        file_content = tk.Frame(file_card, bg=self.colors['bg_secondary'])
        file_content.pack(expand=True, pady=15)
        
        file_buttons = tk.Frame(file_content, bg=self.colors['bg_secondary'])
        file_buttons.pack()
        
        add_files_btn = self.create_modern_button(file_buttons, "📁 Add Files", self.add_files)
        add_files_btn.pack(side=tk.LEFT, padx=10)
        
        add_folder_btn = self.create_modern_button(file_buttons, "📂 Add Folder", self.add_folder)
        add_folder_btn.pack(side=tk.LEFT, padx=10)
        
        clear_btn = self.create_modern_button(file_buttons, "🗑️ Clear All", self.clear_playlist, 
                                             bg_color=self.colors['error'])
        clear_btn.pack(side=tk.LEFT, padx=10)
        
        # Playlist with beautiful design
        playlist_card = tk.Frame(main_container, bg=self.colors['bg_secondary'])
        playlist_card.pack(fill=tk.BOTH, expand=True)
        
        # Playlist header
        playlist_header = tk.Frame(playlist_card, bg=self.colors['bg_secondary'], height=40)
        playlist_header.pack(fill=tk.X, padx=20, pady=(15, 0))
        playlist_header.pack_propagate(False)
        
        tk.Label(playlist_header, text="🎼 Playlist", 
                font=self.heading_font, 
                bg=self.colors['bg_secondary'], 
                fg=self.colors['text_primary']).pack(side=tk.LEFT, pady=10)
        
        self.playlist_count = tk.Label(playlist_header, text="0 songs", 
                                      font=self.small_font, 
                                      bg=self.colors['bg_secondary'], 
                                      fg=self.colors['text_secondary'])
        self.playlist_count.pack(side=tk.RIGHT, pady=10)
        
        # Playlist content with custom styling
        playlist_content = tk.Frame(playlist_card, bg=self.colors['bg_secondary'])
        playlist_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Custom listbox with modern styling
        self.playlist_listbox = tk.Listbox(playlist_content, 
                                          font=self.body_font, 
                                          selectmode=tk.SINGLE, 
                                          bg=self.colors['bg_tertiary'], 
                                          fg=self.colors['text_primary'],
                                          selectbackground=self.colors['accent'],
                                          selectforeground='white',
                                          borderwidth=0,
                                          highlightthickness=0,
                                          activestyle='none')
        self.playlist_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Modern scrollbar
        scrollbar_frame = tk.Frame(playlist_content, bg=self.colors['bg_secondary'], width=12)
        scrollbar_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        scrollbar = ttk.Scrollbar(scrollbar_frame)
        scrollbar.pack(fill=tk.Y, expand=True)
        
        self.playlist_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.playlist_listbox.yview)
        
        # Bind events
        self.playlist_listbox.bind('<Double-1>', self.play_selected_song)
        self.playlist_listbox.bind('<Button-1>', self.on_playlist_select)
        
    def create_circular_button(self, parent, icon, command, size=50, is_main=False):
        """Create a beautiful circular button with enhanced styling"""
        canvas = tk.Canvas(parent, width=size, height=size, 
                          bg=self.colors['bg_secondary'], 
                          highlightthickness=0)
        
        # No shadow effect - clean look
        
        # Create gradient circle using multiple layers
        for i in range(3):
            if is_main:
                # Main play button gets special gradient
                fill_color = self.blend_colors(self.colors['gradient_start'], self.colors['gradient_end'], i/3)
            else:
                # Other buttons get accent gradient
                fill_color = self.blend_colors(self.colors['accent'], self.colors['accent_hover'], i/3)
            
            canvas.create_oval(2+i, 2+i, size-2-i, size-2-i, 
                              fill=fill_color, outline='', width=0)
        
        # No glossy highlight - clean flat look
        
        # Add icon with better font and sizing - larger icons, properly centered
        icon_size = int(size // 2.2) if is_main else int(size // 2.8)
        # Adjust position for better centering of play/pause buttons
        if icon == '▶️':
            x_offset = 2  # Move play button right to center it
        elif icon == '⏸️':
            x_offset = 0  # Pause button is usually fine
        else:
            x_offset = 0  # Other buttons centered normally
        canvas.create_text(size//2 + x_offset, size//2, text=icon, 
                          fill='white', 
                          font=font.Font(size=icon_size, weight='bold'))
        
        # Store references for hover effects
        canvas.button_size = size
        canvas.is_main = is_main
        canvas.original_icon = icon
        
        # Bind events for hover effect
        canvas.bind('<Button-1>', lambda e: command())
        canvas.bind('<Enter>', lambda e: self.on_button_hover_enhanced(canvas, True))
        canvas.bind('<Leave>', lambda e: self.on_button_hover_enhanced(canvas, False))
        
        return canvas
    
    def blend_colors(self, color1, color2, ratio):
        """Blend two hex colors"""
        # Convert hex to RGB
        c1 = [int(color1[i:i+2], 16) for i in (1, 3, 5)]
        c2 = [int(color2[i:i+2], 16) for i in (1, 3, 5)]
        
        # Blend
        blended = [int(c1[i] * (1 - ratio) + c2[i] * ratio) for i in range(3)]
        
        # Convert back to hex
        return f"#{blended[0]:02x}{blended[1]:02x}{blended[2]:02x}"
    
    def on_button_hover_enhanced(self, canvas, is_hover):
        """Enhanced button hover effects"""
        size = canvas.button_size
        is_main = canvas.is_main
        
        if is_hover:
            canvas.config(cursor='hand2')
            # Scale effect - make button slightly larger
            canvas.delete('all')
            
            # No shadow effect on hover - clean look
            
            # Create brighter gradient circle
            for i in range(3):
                if is_main:
                    fill_color = self.blend_colors('#FF8A80', '#80CBC4', i/3)  # Brighter gradient
                else:
                    fill_color = self.blend_colors('#64B5F6', '#42A5F5', i/3)  # Brighter blue
                
                canvas.create_oval(1+i, 1+i, size-1-i, size-1-i, 
                                  fill=fill_color, outline='', width=0)
            
            # No enhanced highlight - clean flat look
            
            # Icon with glow effect - larger hover icons, properly centered
            icon_size = int(size // 2.0) if is_main else int(size // 2.5)
            # Adjust position for better centering of play/pause buttons
            if canvas.original_icon == '▶️':
                x_offset = 2  # Move play button right to center it
            elif canvas.original_icon == '⏸️':
                x_offset = 0  # Pause button is usually fine
            else:
                x_offset = 0  # Other buttons centered normally
            canvas.create_text(size//2 + x_offset, size//2, text=canvas.original_icon, 
                              fill='white', 
                              font=font.Font(size=icon_size, weight='bold'))
        else:
            canvas.config(cursor='')
            # Reset to original state
            canvas.delete('all')
            
            # No shadow effect - clean look
            
            # Create gradient circle
            for i in range(3):
                if is_main:
                    fill_color = self.blend_colors(self.colors['gradient_start'], self.colors['gradient_end'], i/3)
                else:
                    fill_color = self.blend_colors(self.colors['accent'], self.colors['accent_hover'], i/3)
                
                canvas.create_oval(2+i, 2+i, size-2-i, size-2-i, 
                                  fill=fill_color, outline='', width=0)
            
            # No highlight - clean flat look
            
            # Icon - larger normal state icons, properly centered
            icon_size = int(size // 2.2) if is_main else int(size // 2.8)
            # Adjust position for better centering of play/pause buttons
            if canvas.original_icon == '▶️':
                x_offset = 2  # Move play button right to center it
            elif canvas.original_icon == '⏸️':
                x_offset = 0  # Pause button is usually fine
            else:
                x_offset = 0  # Other buttons centered normally
            canvas.create_text(size//2 + x_offset, size//2, text=canvas.original_icon, 
                              fill='white', 
                              font=font.Font(size=icon_size, weight='bold'))
    
    def create_toggle_button(self, parent, text, command, size=35):
        """Create a toggle button"""
        canvas = tk.Canvas(parent, width=size, height=size, 
                          bg=self.colors['bg_secondary'], 
                          highlightthickness=0)
        
        canvas.create_oval(2, 2, size-2, size-2, 
                          fill=self.colors['bg_tertiary'], 
                          outline=self.colors['bg_tertiary'],
                          tags='bg')
        
        canvas.create_text(size//2, size//2, text=text, 
                          fill=self.colors['text_secondary'], 
                          font=font.Font(size=16),
                          tags='text')
        
        canvas.bind('<Button-1>', lambda e: command())
        
        return canvas
    
    def create_modern_button(self, parent, text, command, bg_color=None):
        """Create a modern rectangular button"""
        if bg_color is None:
            bg_color = self.colors['accent']
        
        button = tk.Button(parent, text=text, command=command,
                          font=self.body_font,
                          bg=bg_color,
                          fg='white',
                          relief='flat',
                          padx=20, pady=8,
                          cursor='hand2')
        
        # Bind hover effects
        button.bind('<Enter>', lambda e: button.config(bg=self.colors['accent_hover']))
        button.bind('<Leave>', lambda e: button.config(bg=bg_color))
        
        return button
    
    def on_button_hover(self, canvas, is_hover):
        """Handle button hover effects"""
        if is_hover:
            canvas.config(cursor='hand2')
        else:
            canvas.config(cursor='')
    
    def on_playlist_select(self, event=None):
        """Handle playlist selection"""
        # Add selection animation or effects here
        pass
    
    def add_files(self):
        files = filedialog.askopenfilenames(
            title="Select music files",
            filetypes=[("Audio files", "*.mp3 *.wav *.ogg *.m4a"), ("All files", "*.*")]
        )
        for file in files:
            if file not in self.playlist:
                self.playlist.append(file)
                filename = os.path.basename(file)
                self.playlist_listbox.insert(tk.END, filename)
        self.update_playlist_count()
    
    def add_folder(self):
        folder = filedialog.askdirectory(title="Select music folder")
        if folder:
            audio_extensions = ('.mp3', '.wav', '.ogg', '.m4a')
            for root, dirs, files in os.walk(folder):
                for file in files:
                    if file.lower().endswith(audio_extensions):
                        full_path = os.path.join(root, file)
                        if full_path not in self.playlist:
                            self.playlist.append(full_path)
                            self.playlist_listbox.insert(tk.END, file)
        self.update_playlist_count()
    
    def clear_playlist(self):
        self.stop_music()
        self.playlist.clear()
        self.playlist_listbox.delete(0, tk.END)
        self.current_index = -1
        self.current_song_label.config(text="No song selected")
        self.update_playlist_count()
    
    def update_playlist_count(self):
        """Update the playlist count display"""
        count = len(self.playlist)
        if count == 1:
            self.playlist_count.config(text="1 song")
        else:
            self.playlist_count.config(text=f"{count} songs")
    
    def play_selected_song(self, event=None):
        selection = self.playlist_listbox.curselection()
        if selection:
            self.current_index = selection[0]
            self.play_current_song()
    
    def extract_album_art(self, file_path):
        """Extract album art from music file"""
        try:
            audio_file = File(file_path)
            if audio_file is None:
                return None
            
            artwork = None
            
            # Handle different file types
            if isinstance(audio_file, MP3):
                for key in audio_file.tags.keys():
                    if key.startswith('APIC:'):
                        artwork = audio_file.tags[key].data
                        break
            elif isinstance(audio_file, FLAC):
                if audio_file.pictures:
                    artwork = audio_file.pictures[0].data
            elif isinstance(audio_file, MP4):
                if 'covr' in audio_file.tags:
                    artwork = audio_file.tags['covr'][0]
            
            if artwork:
                # Convert to PIL Image
                image = Image.open(io.BytesIO(artwork))
                # Resize to fit album art frame
                image = image.resize((120, 120), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(image)
            
        except Exception as e:
            print(f"Error extracting album art: {e}")
        
        return None
    
    def get_metadata(self, file_path):
        """Extract metadata from music file"""
        try:
            audio_file = File(file_path)
            if audio_file is None:
                return {}
            
            metadata = {
                'title': 'Unknown Title',
                'artist': 'Unknown Artist',
                'album': 'Unknown Album',
                'duration': 0
            }
            
            # Get title
            if 'TIT2' in audio_file.tags:  # MP3
                metadata['title'] = str(audio_file.tags['TIT2'][0])
            elif 'TITLE' in audio_file.tags:  # FLAC/OGG
                metadata['title'] = str(audio_file.tags['TITLE'][0])
            elif '\xa9nam' in audio_file.tags:  # MP4
                metadata['title'] = str(audio_file.tags['\xa9nam'][0])
            
            # Get artist
            if 'TPE1' in audio_file.tags:  # MP3
                metadata['artist'] = str(audio_file.tags['TPE1'][0])
            elif 'ARTIST' in audio_file.tags:  # FLAC/OGG
                metadata['artist'] = str(audio_file.tags['ARTIST'][0])
            elif '\xa9ART' in audio_file.tags:  # MP4
                metadata['artist'] = str(audio_file.tags['\xa9ART'][0])
            
            # Get album
            if 'TALB' in audio_file.tags:  # MP3
                metadata['album'] = str(audio_file.tags['TALB'][0])
            elif 'ALBUM' in audio_file.tags:  # FLAC/OGG
                metadata['album'] = str(audio_file.tags['ALBUM'][0])
            elif '\xa9alb' in audio_file.tags:  # MP4
                metadata['album'] = str(audio_file.tags['\xa9alb'][0])
            
            # Get duration
            if hasattr(audio_file, 'info') and hasattr(audio_file.info, 'length'):
                metadata['duration'] = int(audio_file.info.length)
            
            return metadata
            
        except Exception as e:
            print(f"Error extracting metadata: {e}")
            return {
                'title': os.path.splitext(os.path.basename(file_path))[0],
                'artist': 'Unknown Artist',
                'album': 'Unknown Album',
                'duration': 0
            }
    
    def update_album_art(self, file_path):
        """Update album art display"""
        album_art = self.extract_album_art(file_path)
        
        if album_art:
            self.album_art_label.config(image=album_art, text="")
            self.album_art_label.image = album_art  # Keep a reference
        else:
            # Reset to default music note
            self.album_art_label.config(image="", text="♪", 
                                       font=font.Font(size=48),
                                       fg=self.colors['text_secondary'])
    
    def play_current_song(self):
        if 0 <= self.current_index < len(self.playlist):
            self.current_song = self.playlist[self.current_index]
            try:
                # Get metadata
                metadata = self.get_metadata(self.current_song)
                
                pygame.mixer.music.load(self.current_song)
                pygame.mixer.music.play()
                self.is_playing = True
                self.is_paused = False
                
                # Update GUI with metadata
                self.current_song_label.config(text=metadata['title'])
                self.artist_label.config(text=f"by {metadata['artist']}")
                self.album_label.config(text=f"from {metadata['album']}")
                self.status_label.config(text="♪ Now Playing")
                
                # Update time display
                if metadata['duration'] > 0:
                    self.time_total.config(text=self.format_time(metadata['duration']))
                
                # Update album art
                self.update_album_art(self.current_song)
                
                # Highlight current song in playlist
                self.playlist_listbox.selection_clear(0, tk.END)
                self.playlist_listbox.selection_set(self.current_index)
                self.playlist_listbox.see(self.current_index)
                
                # Reset position counter
                self.position = 0
                
            except pygame.error as e:
                messagebox.showerror("Error", f"Could not play file: {e}")
    
    def toggle_play_pause(self):
        if not self.playlist:
            messagebox.showwarning("Warning", "No songs in playlist!")
            return
        
        if self.is_playing:
            if self.is_paused:
                pygame.mixer.music.unpause()
                self.is_paused = False
                # Note: Canvas button text updates handled visually
            else:
                pygame.mixer.music.pause()
                self.is_paused = True
                # Note: Canvas button text updates handled visually
        else:
            if self.current_index == -1:
                self.current_index = 0
            self.play_current_song()
    
    def stop_music(self):
        pygame.mixer.music.stop()
        self.is_playing = False
        self.is_paused = False
        self.position = 0
        # Reset display
        self.time_current.config(text="00:00")
        self.time_total.config(text="00:00")
    
    def next_song(self):
        if not self.playlist:
            return
        
        if self.shuffle:
            self.current_index = random.randint(0, len(self.playlist) - 1)
        else:
            self.current_index = (self.current_index + 1) % len(self.playlist)
        
        self.play_current_song()
    
    def previous_song(self):
        if not self.playlist:
            return
        
        if self.shuffle:
            self.current_index = random.randint(0, len(self.playlist) - 1)
        else:
            self.current_index = (self.current_index - 1) % len(self.playlist)
        
        self.play_current_song()
    
    def change_volume(self, value):
        self.volume = float(value) / 100
        pygame.mixer.music.set_volume(self.volume)
    
    def toggle_shuffle(self):
        self.shuffle = not self.shuffle
        # Update visual state of shuffle button
        if hasattr(self, 'shuffle_btn'):
            if self.shuffle:
                # Change button appearance when active
                self.shuffle_btn.itemconfig('bg', fill=self.colors['accent'])
                self.shuffle_btn.itemconfig('text', fill='white')
            else:
                # Reset button appearance when inactive
                self.shuffle_btn.itemconfig('bg', fill=self.colors['bg_tertiary'])
                self.shuffle_btn.itemconfig('text', fill=self.colors['text_secondary'])
    
    def toggle_repeat(self):
        self.repeat = not self.repeat
        # Update visual state of repeat button
        if hasattr(self, 'repeat_btn'):
            if self.repeat:
                # Change button appearance when active
                self.repeat_btn.itemconfig('bg', fill=self.colors['accent'])
                self.repeat_btn.itemconfig('text', fill='white')
            else:
                # Reset button appearance when inactive
                self.repeat_btn.itemconfig('bg', fill=self.colors['bg_tertiary'])
                self.repeat_btn.itemconfig('text', fill=self.colors['text_secondary'])
    
    def format_time(self, seconds):
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"
    
    def seek_music(self, event):
        """Seek to position in song based on progress bar click"""
        if not self.is_playing or not self.current_song:
            return
        
        # Get click position as percentage of progress bar
        canvas_width = self.progress_canvas.winfo_width()
        click_x = event.x
        percentage = click_x / canvas_width
        
        # Calculate new position based on song duration
        try:
            metadata = self.get_metadata(self.current_song)
            if metadata['duration'] > 0:
                new_position = int(percentage * metadata['duration'])
                # Note: pygame doesn't support seeking, so we restart the song
                # and update our position counter
                pygame.mixer.music.load(self.current_song)
                pygame.mixer.music.play(start=new_position if new_position < metadata['duration'] else 0)
                self.position = new_position
        except Exception as e:
            print(f"Error seeking: {e}")
    
    def update_progress_bar(self):
        """Update the visual progress bar"""
        if not hasattr(self, 'progress_canvas') or not self.current_song:
            return
        
        try:
            # Clear the progress bar
            self.progress_canvas.delete('progress')
            
            # Get song metadata for duration
            metadata = self.get_metadata(self.current_song)
            if metadata['duration'] > 0 and self.position > 0:
                # Calculate progress percentage
                progress_percent = min(self.position / metadata['duration'], 1.0)
                
                # Get canvas dimensions
                canvas_width = self.progress_canvas.winfo_width()
                canvas_height = self.progress_canvas.winfo_height()
                
                if canvas_width > 1:  # Make sure canvas is rendered
                    # Draw progress bar
                    progress_width = int(canvas_width * progress_percent)
                    if progress_width > 0:
                        self.progress_canvas.create_rectangle(
                            0, 0, progress_width, canvas_height,
                            fill=self.colors['accent'], outline='',
                            tags='progress'
                        )
        except Exception as e:
            print(f"Error updating progress bar: {e}")
    
    def update_progress(self):
        while True:
            try:
                if self.is_playing and not self.is_paused:
                    if not pygame.mixer.music.get_busy():
                        # Song ended
                        if self.repeat:
                            self.play_current_song()
                        else:
                            self.next_song()
                    else:
                        # Update progress (this is a simplified version)
                        self.position += 1
                        # Update time display and progress bar
                        self.root.after(0, lambda: (
                            self.time_current.config(text=f"{self.format_time(self.position)}"),
                            self.update_progress_bar()
                        ))
                
                time.sleep(1)
            except:
                break

def main():
    root = tk.Tk()
    app = BeautifulMusicPlayer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
