import streamlit as st
from typing import List
from models import Video, Category, Comment
from utils import format_play_count, generate_star_rating, truncate_text, format_date
from session import get_current_user, set_page, set_selected_video, is_logged_in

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
        <div style="
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            padding: 1rem 2rem;
            border-radius: 12px;
            margin-bottom: 1.5rem;
        ">
            <div style="
                font-size: 1.5rem;
                font-weight: bold;
                background: linear-gradient(90deg, #e50914, #ff6b6b);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            ">🎬 云悦视频</div>
        </div>
    """, unsafe_allow_html=True)
    
    col_logo, col_nav, col_user = st.columns([1, 3, 2])
    
    with col_logo:
        st.write('')
    
    with col_nav:
        nav_cols = st.columns(4)
        with nav_cols[0]:
            if st.button('🏠 首页', key='nav_home', use_container_width=True):
                set_page('home')
                st.rerun()
        with nav_cols[1]:
            if st.button('📚 分类', key='nav_categories', use_container_width=True):
                set_page('categories')
                st.rerun()
        with nav_cols[2]:
            if st.button('🔍 搜索', key='nav_search', use_container_width=True):
                set_page('search')
                st.rerun()
        with nav_cols[3]:
            if st.button('📊 推荐', key='nav_popular', use_container_width=True):
                set_page('home')
                st.rerun()
    
    with col_user:
        if user:
            user_cols = st.columns(5)
            with user_cols[0]:
                if st.button('收藏', key='btn_favorites', use_container_width=True):
                    set_page('favorites')
                    st.rerun()
            with user_cols[1]:
                if st.button('历史', key='btn_history', use_container_width=True):
                    set_page('history')
                    st.rerun()
            with user_cols[2]:
                if st.button('个人', key='btn_profile', use_container_width=True):
                    set_page('profile')
                    st.rerun()
            with user_cols[3]:
                if user.get('role') == 'admin':
                    if st.button('管理', key='btn_admin', use_container_width=True):
                        set_page('admin')
                        st.rerun()
                else:
                    st.write('')
            with user_cols[4]:
                if st.button('退出', key='btn_logout', use_container_width=True):
                    from session import logout
                    logout()
                    st.rerun()
        else:
            auth_cols = st.columns(2)
            with auth_cols[0]:
                if st.button('登录', key='btn_login', use_container_width=True):
                    set_page('login')
                    st.rerun()
            with auth_cols[1]:
                if st.button('注册', key='btn_register', use_container_width=True):
                    set_page('register')
                    st.rerun()

def render_footer():
    st.markdown("""
        <div style="
            text-align: center;
            padding: 2rem;
            margin-top: 3rem;
            border-top: 1px solid #2d2d44;
            color: #666;
        ">
            <p>🎬 云悦视频 © 2024 | 流媒体视频平台</p>
            <p style="font-size: 0.8rem;">基于 Streamlit + Python 构建</p>
        </div>
    """, unsafe_allow_html=True)

def render_video_card(video: Video, key_prefix: str = ''):
    from database import FavoriteService
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #1e1e30 0%, #252540 100%);
                border-radius: 12px;
                padding: 0.75rem;
                border: 1px solid #333;
            ">
                <div style="
                    background: linear-gradient(135deg, #2d2d44 0%, #1a1a2e 100%);
                    border-radius: 8px;
                    height: 140px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 2.5rem;
                    margin-bottom: 0.75rem;
                ">🎬</div>
                <div style="
                    font-weight: bold;
                    margin-bottom: 0.5rem;
                    white-space: nowrap;
                    overflow: hidden;
                    text-overflow: ellipsis;
                ">{video.title}</div>
                <div style="
                    display: flex;
                    justify-content: space-between;
                    font-size: 0.8rem;
                    color: #888;
                ">
                    <span>{generate_star_rating(video.rating, 5)}</span>
                    <span>{format_play_count(video.play_count)}播放</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    btn_cols = st.columns([2, 1])
    with btn_cols[0]:
        if st.button(f'播放', key=f'play_{key_prefix}_{video.id}', use_container_width=True):
            set_selected_video(video.id)
            set_page('player')
            st.rerun()
    
    with btn_cols[1]:
        user = get_current_user()
        if user:
            is_fav = FavoriteService.is_favorite(user['id'], video.id)
            fav_label = '已收藏' if is_fav else '收藏'
            if st.button(fav_label, key=f'fav_{key_prefix}_{video.id}', use_container_width=True):
                if is_fav:
                    FavoriteService.remove_favorite(user['id'], video.id)
                else:
                    FavoriteService.add_favorite(user['id'], video.id)
                st.rerun()

def render_video_grid(videos: List[Video], columns: int = 4, key_prefix: str = ''):
    if not videos:
        st.info('暂无视频')
        return
    
    for i in range(0, len(videos), columns):
        cols = st.columns(columns)
        for j in range(columns):
            if i + j < len(videos):
                with cols[j]:
                    render_video_card(videos[i + j], key_prefix=f"{key_prefix}_{i}_{j}")

def render_carousel(videos: List[Video]):
    if not videos:
        return
    
    featured = [v for v in videos if v.is_featured][:5]
    if not featured:
        featured = videos[:5]
    
    if 'carousel_idx' not in st.session_state:
        st.session_state['carousel_idx'] = 0
    
    idx = st.session_state['carousel_idx']
    video = featured[idx % len(featured)]
    
    st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            border-radius: 12px;
            padding: 2rem;
            margin-bottom: 2rem;
        ">
            <h2 style="
                font-size: 2rem;
                font-weight: bold;
                margin-bottom: 1rem;
            ">{video.title}</h2>
            <p style="
                color: #a0a0b0;
                margin-bottom: 1.5rem;
                line-height: 1.6;
            ">{truncate_text(video.description, 200)}</p>
        </div>
    """, unsafe_allow_html=True)
    
    meta_cols = st.columns(4)
    with meta_cols[0]:
        st.metric('评分', f'{video.rating:.1f} ⭐')
    with meta_cols[1]:
        st.metric('播放量', format_play_count(video.play_count))
    with meta_cols[2]:
        st.metric('年份', str(video.release_year) if video.release_year else '未知')
    with meta_cols[3]:
        st.metric('状态', '剧集' if video.is_series else '电影')
    
    btn_cols = st.columns(4)
    with btn_cols[0]:
        if st.button('▶️ 立即播放', key='carousel_play_now', use_container_width=True):
            set_selected_video(video.id)
            set_page('player')
            st.rerun()
    with btn_cols[1]:
        if st.button('◀ 上一个', key='carousel_prev', use_container_width=True):
            st.session_state['carousel_idx'] = (idx - 1) % len(featured)
            st.rerun()
    with btn_cols[2]:
        if st.button('下一个 ▶', key='carousel_next', use_container_width=True):
            st.session_state['carousel_idx'] = (idx + 1) % len(featured)
            st.rerun()
    with btn_cols[3]:
        st.write(f'{idx + 1}/{len(featured)}')

def render_category_nav(categories: List[Category]):
    from session import get_category
    
    selected_id = get_category()
    
    all_cats = [{'id': None, 'name': '全部', 'icon': '🔥'}]
    for cat in categories:
        all_cats.append({'id': cat.id, 'name': cat.name, 'icon': cat.icon or '🎬'})
    
    cols = st.columns(len(all_cats))
    
    for i, cat in enumerate(all_cats):
        with cols[i]:
            is_active = (selected_id is None and cat['id'] is None) or (selected_id == cat['id'])
            btn_type = 'primary' if is_active else 'secondary'
            if st.button(f"{cat['icon']} {cat['name']}", key=f'catnav_{cat["id"] or 0}', use_container_width=True, type=btn_type):
                from session import set_category
                set_category(cat['id'])
                st.rerun()

def render_search_bar():
    col1, col2 = st.columns([4, 1])
    
    with col1:
        query = st.text_input(
            '',
            placeholder='搜索电影、电视剧、演员、标签...',
            key='search_input'
        )
    
    with col2:
        search_clicked = st.button('🔍 搜索', use_container_width=True, key='do_search')
    
    if search_clicked and query:
        from session import set_search_query
        set_search_query(query)
        set_page('search')
        st.rerun()
    
    return query

def render_pagination(current_page: int, total_pages: int, key_prefix: str = ''):
    if total_pages <= 1:
        return current_page
    
    col_prev, col_info, col_next = st.columns([1, 2, 1])
    
    new_page = current_page
    
    with col_prev:
        if current_page > 1:
            if st.button('◀ 上一页', key=f'{key_prefix}_prev_page', use_container_width=True):
                new_page = current_page - 1
    
    with col_info:
        st.markdown(f'<div style="text-align: center; padding: 0.5rem;">第 {current_page} 页 / 共 {total_pages} 页</div>', unsafe_allow_html=True)
    
    with col_next:
        if current_page < total_pages:
            if st.button('下一页 ▶', key=f'{key_prefix}_next_page', use_container_width=True):
                new_page = current_page + 1
    
    return new_page

def render_comment(comment: Comment):
    from database import UserService
    
    user = UserService.get_user_by_id(comment.user_id)
    username = user.nickname if user and user.nickname else (user.username if user else '未知用户')
    
    rating_stars = generate_star_rating(comment.rating, 5) if comment.rating > 0 else ''
    
    st.markdown(f"""
        <div style="
            background: #1e1e30;
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 1rem;
            border-left: 3px solid #e50914;
        ">
            <div style="
                display: flex;
                align-items: center;
                margin-bottom: 0.75rem;
            ">
                <div style="
                    width: 36px;
                    height: 36px;
                    border-radius: 50%;
                    background: linear-gradient(135deg, #e50914, #ff6b6b);
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-weight: bold;
                    margin-right: 0.75rem;
                ">{username[0] if username else '?'}</div>
                <div>
                    <div style="font-weight: bold;">{username}</div>
                    <div style="font-size: 0.8rem; color: #666;">{format_date(comment.created_at)}</div>
                </div>
                <div style="margin-left: auto; color: #ffd700;">{rating_stars}</div>
            </div>
            <div style="color: #ccc; line-height: 1.6;">{comment.content}</div>
        </div>
    """, unsafe_allow_html=True)
