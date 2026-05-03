import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE_CONFIG = {
    'path': os.path.join(BASE_DIR, 'data', 'streaming.db'),
    'echo': False
}

SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

STREAMLIT_CONFIG = {
    'page_title': '云悦视频 - 流媒体平台',
    'page_icon': '🎬',
    'layout': 'wide',
    'initial_sidebar_state': 'collapsed'
}

VIDEO_CONFIG = {
    'allowed_formats': ['mp4', 'webm', 'ogg'],
    'thumbnail_size': (320, 180),
    'uploads_dir': os.path.join(BASE_DIR, 'uploads'),
    'thumbnails_dir': os.path.join(BASE_DIR, 'uploads', 'thumbnails')
}

PAGINATION_CONFIG = {
    'videos_per_page': 12,
    'comments_per_page': 10
}

ADMIN_CONFIG = {
    'admin_role': 'admin',
    'user_role': 'user'
}

RATINGS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]

PLAYBACK_SPEEDS = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]

VIDEO_QUALITIES = ['480p', '720p', '1080p', '4K']
