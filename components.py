import streamlit as st
from typing import List, Optional, Dict, Any
from models import Video, Category, Comment
from utils import format_play_count, generate_star_rating, truncate_text, format_date
from session import get_current_user, is_favorite, set_page, set_selected_video, is_logged_in

def render_notification():
    from session import get_notification, clear_notification
    
    notification = get_notification()
    if notification:
        if notification['type'] == 'success':
            st.success(notification['message'])
        elif notification['type'] == 'error':
            st.error(notification['message'])
        elif notification['type'] == 'warning':
            st.warning(notification['message'])
        else:
            st.info(notification['message'])
        clear_notification()

def render_header():
    user = get_current_user()
    
    st.markdown("""
        <style>
        .header-container {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem 2rem;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            border-bottom: 1px solid #2d2d44;
            margin-bottom: 1rem;
        }
        .logo {
            font-size: 1.8rem;
            font-weight: bold;
            background: linear-gradient(90deg, #e50914, #ff6b6b);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .nav-links {
            display: flex;
            gap: 2rem;
            align-items: center;
        }
        .nav-link {
            color: #a0a0b0;
            text-decoration: none;
            font-size: 1rem;
            transition: color 0.3s;
            cursor: pointer;
        }
        .nav-link:hover {
            color: #fff;
        }
        .user-actions {
            display: flex;
            gap: 1rem;
            align-items: center;
        }
        .avatar-circle {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: linear-gradient(135deg, #e50914, #ff6b6b);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            color: white;
            cursor: pointer;
        }
        </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 3, 1])
    
    with col1:
        st.markdown('<div class="logo">🎬 云悦视频</div>', unsafe_allow_html=True)
    
    with col2:
        nav_cols = st.columns(6)
        nav_items = [
            ('home', '🏠 首页'),
            ('categories', '📚 分类'),
            ('search', '🔍 搜索'),
        ]
        
        for i, (page_key, label) in enumerate(nav_items):
            with nav_cols[i]:
                if st.button(label, key=f'nav_{page_key}', use_container_width=True):
                    from session import set_page
                    set_page(page_key)
                    st.rerun()
    
    with col3:
        if user:
            cols = st.columns(4)
            with cols[0]:
                if st.button('❤️', key='favorites_btn', help='我的收藏'):
                    from session import set_page
                    set_page('favorites')
                    st.rerun()
            with cols[1]:
                if st.button('📺', key='history_btn', help='观看历史'):
                    from session import set_page
                    set_page('history')
                    st.rerun()
            with cols[2]:
                if st.button('👤', key='profile_btn', help='个人中心'):
                    from session import set_page
                    set_page('profile')
                    st.rerun()
            with cols[3]:
                if st.button('🚪', key='logout_btn', help='退出登录'):
                    from session import logout
                    logout()
                    st.rerun()
        else:
            cols = st.columns(2)
            with cols[0]:
                if st.button('登录', key='login_btn', use_container_width=True):
                    from session import set_page
                    set_page('login')
                    st.rerun()
            with cols[1]:
                if st.button('注册', key='register_btn', use_container_width=True):
                    from session import set_page
                    set_page('register')
                    st.rerun()

def render_footer():
    st.markdown("""
        <style>
        .footer {
            text-align: center;
            padding: 2rem;
            color: #666;
            border-top: 1px solid #2d2d44;
            margin-top: 3rem;
        }
        </style>
        <div class="footer">
            <p>🎬 云悦视频 © 2024 | 流媒体视频平台</p>
            <p style="font-size: 0.8rem;">基于 Streamlit + Python 构建</p>
        </div>
    """, unsafe_allow_html=True)

def render_video_card(video: Video, show_details: bool = True, key_prefix: str = ''):
    from database import CategoryService
    
    category = CategoryService.get_category_by_id(video.category_id)
    category_name = category.name if category else '未知'
    
    st.markdown(f"""
        <style>
        .video-card {{
            background: linear-gradient(135deg, #1e1e30 0%, #252540 100%);
            border-radius: 12px;
            overflow: hidden;
            transition: transform 0.3s, box-shadow 0.3s;
            cursor: pointer;
            border: 1px solid #333;
        }}
        .video-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(229, 9, 20, 0.2);
        }}
        .video-thumbnail {{
            width: 100%;
            height: 180px;
            background: linear-gradient(135deg, #2d2d44 0%, #1a1a2e 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 3rem;
            position: relative;
        }}
        .play-overlay {{
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            font-size: 4rem;
            opacity: 0;
            transition: opacity 0.3s;
        }}
        .video-card:hover .play-overlay {{
            opacity: 1;
        }}
        .video-info {{
            padding: 1rem;
        }}
        .video-title {{
            font-weight: bold;
            font-size: 1rem;
            margin-bottom: 0.5rem;
            color: #fff;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .video-meta {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.85rem;
            color: #888;
        }}
        .badge {{
            display: inline-block;
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
            font-size: 0.75rem;
            margin-right: 0.5rem;
        }}
        .badge-featured {{
            background: linear-gradient(90deg, #e50914, #ff6b6b);
            color: white;
        }}
        .badge-series {{
            background: #4a4a6a;
            color: #ddd;
        }}
        </style>
    """, unsafe_allow_html=True)
    
    with st.container():
        badges = []
        if video.is_featured:
            badges.append('<span class="badge badge-featured">精选</span>')
        if video.is_series:
            badges.append(f'<span class="badge badge-series">连载 {video.total_episodes}集</span>')
        
        badge_html = ''.join(badges)
        
        st.markdown(f"""
            <div class="video-card" id="video_{video.id}">
                <div class="video-thumbnail">
                    🎬
                    <div class="play-overlay">▶️</div>
                </div>
                <div class="video-info">
                    {badge_html}
                    <div class="video-title">{video.title}</div>
                    <div class="video-meta">
                        <span>{generate_star_rating(video.rating, 5)}</span>
                        <span>{format_play_count(video.play_count)}播放</span>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        with col1:
            if st.button(f"播放", key=f"play_{key_prefix}_{video.id}"):
                set_selected_video(video.id)
                set_page('player')
                st.rerun()
        with col2:
            user = get_current_user()
            if user:
                from database import FavoriteService
                is_fav = FavoriteService.is_favorite(user['id'], video.id)
                fav_icon = '💔' if is_fav else '❤️'
                if st.button(fav_icon, key=f"fav_{key_prefix}_{video.id}"):
                    if is_fav:
                        FavoriteService.remove_favorite(user['id'], video.id)
                    else:
                        FavoriteService.add_favorite(user['id'], video.id)
                    st.rerun()

def render_video_grid(videos: List[Video], columns: int = 4, key_prefix: str = ''):
    for i in range(0, len(videos), columns):
        cols = st.columns(columns)
        for j in range(columns):
            if i + j < len(videos):
                with cols[j]:
                    render_video_card(videos[i + j], key_prefix=f"{key_prefix}_{i}_{j}")

def render_carousel(videos: List[Video]):
    if not videos:
        return
    
    st.markdown("""
        <style>
        .carousel-container {
            position: relative;
            margin-bottom: 2rem;
            border-radius: 12px;
            overflow: hidden;
        }
        .carousel-slide {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            padding: 3rem;
            min-height: 300px;
            display: flex;
            align-items: center;
        }
        .carousel-content {
            flex: 1;
            padding-right: 2rem;
        }
        .carousel-title {
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 1rem;
            background: linear-gradient(90deg, #fff, #ff6b6b);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .carousel-description {
            color: #a0a0b0;
            margin-bottom: 1.5rem;
            line-height: 1.6;
        }
        .carousel-meta {
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
            color: #888;
        }
        .carousel-poster {
            width: 200px;
            height: 300px;
            background: linear-gradient(135deg, #2d2d44 0%, #1a1a2e 100%);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 5rem;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }
        </style>
    """, unsafe_allow_html=True)
    
    featured_videos = [v for v in videos if v.is_featured][:5]
    if not featured_videos:
        featured_videos = videos[:5]
    
    if 'carousel_index' not in st.session_state:
        st.session_state['carousel_index'] = 0
    
    idx = st.session_state['carousel_index']
    video = featured_videos[idx % len(featured_videos)]
    
    with st.container():
        st.markdown(f"""
            <div class="carousel-container">
                <div class="carousel-slide">
                    <div class="carousel-content">
                        <div class="carousel-title">{video.title}</div>
                        <div class="carousel-description">{truncate_text(video.description, 200)}</div>
                        <div class="carousel-meta">
                            <span>⭐ {video.rating:.1f}</span>
                            <span>👁️ {format_play_count(video.play_count)} 播放</span>
                            <span>📅 {video.release_year}</span>
                        </div>
                    </div>
                    <div class="carousel-poster">🎬</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns([2, 1, 1, 2])
        with col1:
            if st.button('▶️ 立即播放', use_container_width=True, key='carousel_play'):
                set_selected_video(video.id)
                set_page('player')
                st.rerun()
        with col2:
            if st.button('◀ 上一个', key='prev_carousel'):
                st.session_state['carousel_index'] = (idx - 1) % len(featured_videos)
                st.rerun()
        with col3:
            if st.button('下一个 ▶', key='next_carousel'):
                st.session_state['carousel_index'] = (idx + 1) % len(featured_videos)
                st.rerun()

def render_category_nav(categories: List[Category]):
    st.markdown("""
        <style>
        .category-nav {
            display: flex;
            gap: 1rem;
            padding: 1rem 0;
            margin-bottom: 1rem;
            overflow-x: auto;
        }
        .category-item {
            padding: 0.75rem 1.5rem;
            background: #252540;
            border-radius: 25px;
            cursor: pointer;
            transition: all 0.3s;
            white-space: nowrap;
            border: 1px solid #333;
        }
        .category-item:hover {
            background: linear-gradient(90deg, #e50914, #ff6b6b);
            transform: translateY(-2px);
        }
        .category-item.active {
            background: linear-gradient(90deg, #e50914, #ff6b6b);
        }
        </style>
    """, unsafe_allow_html=True)
    
    from session import get_category
    
    selected_id = get_category()
    
    cols = st.columns(len(categories) + 1)
    
    with cols[0]:
        is_active = selected_id is None
        btn_style = f"background: {'linear-gradient(90deg, #e50914, #ff6b6b)' if is_active else '#252540'}; color: white; border: none; border-radius: 25px; padding: 0.75rem 1.5rem; cursor: pointer; width: 100%;"
        if st.button('🔥 全部', key='cat_all'):
            from session import set_category
            set_category(None)
            st.rerun()
    
    for i, cat in enumerate(categories):
        with cols[i + 1]:
            is_active = selected_id == cat.id
            if st.button(f'{cat.icon} {cat.name}', key=f'cat_{cat.id}'):
                from session import set_category
                set_category(cat.id)
                st.rerun()

def render_search_bar():
    st.markdown("""
        <style>
        .search-container {
            margin-bottom: 2rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        query = st.text_input(
            '',
            placeholder='🔍 搜索电影、电视剧、演员...',
            key='main_search'
        )
    
    with col2:
        search_clicked = st.button('搜索', use_container_width=True, key='search_btn')
    
    if search_clicked and query:
        from session import set_search_query
        set_search_query(query)
        from session import set_page
        set_page('search')
        st.rerun()
    
    return query

def render_pagination(current_page: int, total_pages: int, key_prefix: str = ''):
    if total_pages <= 1:
        return
    
    st.markdown("""
        <style>
        .pagination {
            display: flex;
            justify-content: center;
            gap: 0.5rem;
            margin-top: 2rem;
            padding: 1rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    cols = st.columns(7)
    page_range = max(1, current_page - 2), min(total_pages, current_page + 2)
    
    with cols[0]:
        if current_page > 1:
            if st.button('◀ 上一页', key=f"{key_prefix}_prev"):
                return current_page - 1
    
    for i, page in enumerate(range(page_range[0], page_range[1] + 1)):
        if i + 1 < 7:
            with cols[i + 1]:
                if st.button(
                    str(page),
                    key=f"{key_prefix}_page_{page}",
                    type='primary' if page == current_page else 'secondary'
                ):
                    return page
    
    with cols[6]:
        if current_page < total_pages:
            if st.button('下一页 ▶', key=f"{key_prefix}_next"):
                return current_page + 1
    
    return current_page

def render_comment(comment: Comment, show_user: bool = True):
    from database import UserService
    
    user = UserService.get_user_by_id(comment.user_id)
    username = user.nickname if user else '未知用户'
    avatar_char = username[0] if username else '?'
    
    st.markdown("""
        <style>
        .comment-card {
            background: #1e1e30;
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 1rem;
            border-left: 3px solid #e50914;
        }
        .comment-header {
            display: flex;
            align-items: center;
            margin-bottom: 0.75rem;
        }
        .comment-avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: linear-gradient(135deg, #e50914, #ff6b6b);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            margin-right: 1rem;
        }
        .comment-user-info {
            flex: 1;
        }
        .comment-username {
            font-weight: bold;
            color: #fff;
        }
        .comment-date {
            font-size: 0.8rem;
            color: #666;
        }
        .comment-rating {
            color: #ffd700;
        }
        .comment-content {
            color: #ccc;
            line-height: 1.6;
        }
        </style>
    """, unsafe_allow_html=True)
    
    rating_stars = generate_star_rating(comment.rating, 5) if comment.rating > 0 else ''
    
    st.markdown(f"""
        <div class="comment-card">
            <div class="comment-header">
                <div class="comment-avatar">{avatar_char}</div>
                <div class="comment-user-info">
                    <div class="comment-username">{username}</div>
                    <div class="comment-date">{format_date(comment.created_at)}</div>
                </div>
                <div class="comment-rating">{rating_stars}</div>
            </div>
            <div class="comment-content">{comment.content}</div>
        </div>
    """, unsafe_allow_html=True)
