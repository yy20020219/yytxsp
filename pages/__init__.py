from .page_home import render as render_home
from .page_login import render as render_login
from .page_register import render as render_register
from .page_profile import render as render_profile
from .page_player import render as render_player
from .page_history import render as render_history
from .page_favorites import render as render_favorites
from .page_search import render as render_search
from .page_categories import render as render_categories
from .page_admin import render as render_admin

__all__ = [
    'render_home',
    'render_login',
    'render_register',
    'render_profile',
    'render_player',
    'render_history',
    'render_favorites',
    'render_search',
    'render_categories',
    'render_admin'
]
