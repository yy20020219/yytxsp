import streamlit as st
from config import STREAMLIT_CONFIG, PLAYBACK_SPEEDS, VIDEO_QUALITIES
from session import (
    init_session, get_page, set_page, is_logged_in, is_admin,
    get_current_user, set_selected_video, get_selected_video,
    get_category, set_category, get_search_query, set_search_query,
    get_player_state, update_player_state, login, register, logout,
    get_notification, clear_notification
)
from database import (
    VideoService, CategoryService, UserService, EpisodeService,
    WatchHistoryService, FavoriteService, CommentService
)
from utils import (
    format_play_count, generate_star_rating, format_duration,
    format_date, hash_password, verify_password
)
import urllib.parse

MOVIE_THUMBNAILS = {
    '星际穿越': 'epic sci-fi movie poster interstellar, space exploration, wormhole, black hole, dramatic cinematic lighting, dark blue and orange color scheme, IMAX style',
    '盗梦空间': 'inception movie poster style, spinning top, dream layers, city folding, surreal architecture, dark thriller atmosphere, Leonardo DiCaprio style',
    '肖申克的救赎': 'shawshank redemption movie poster, prison drama, hope and freedom theme, dramatic lighting, tim robbins morgan freeman, classic film poster style',
    '阿甘正传': 'forrest gump movie poster, feather floating, tom hanks sitting on bench, warm nostalgic colors, american history theme, heartwarming drama',
    '狂飙': 'chinese crime drama poster, dark gritty atmosphere, gangster vs police, zhang yi zhang songwen style, intense dramatic lighting, chinese characters',
    '三体': 'three body problem sci-fi poster, chinese sci-fi epic, aliens and human confrontation, VR headset, dark forest theory, futuristic technology',
    '进击的巨人': 'attack on titan anime poster, colossal titan breaking wall, eren mikasa armin, dark fantasy action, intense battle scene, japanese anime style',
    '鬼灭之刃': 'demon slayer kimetsu no yaiba poster, tanjiro kamado with sword, nezuko, japanese edo period, vibrant colors, ufotable animation style, cherry blossoms',
    '地球脉动': 'planet earth documentary poster, stunning nature landscape, wildlife animals, david attenborough style, breathtaking scenery, blue planet theme',
}

def get_video_thumbnail(title):
    prompt = MOVIE_THUMBNAILS.get(title)
    if not prompt:
        prompt = f'movie poster for {title}, cinematic, dramatic lighting, professional film poster design'
    encoded_prompt = urllib.parse.quote(prompt)
    return f'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt={encoded_prompt}&image_size=landscape_16_9'

st.set_page_config(
    page_title=STREAMLIT_CONFIG['page_title'],
    page_icon=STREAMLIT_CONFIG['page_icon'],
    layout=STREAMLIT_CONFIG['layout'],
    initial_sidebar_state=STREAMLIT_CONFIG['initial_sidebar_state']
)

st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

.stApp {
    background: linear-gradient(135deg, #0f0f1e 0%, #1a1a2e 100%);
}

div.stButton > button {
    background: linear-gradient(90deg, #e50914, #ff6b6b);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 500;
    transition: all 0.3s ease;
}

div.stButton > button:hover {
    background: linear-gradient(90deg, #ff1a1a, #ff8080);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(229, 9, 20, 0.3);
}

div.stButton > button:active {
    transform: translateY(0);
}

div.stTextInput > div > div > input {
    background: #252540;
    color: white;
    border: 1px solid #444;
    border-radius: 8px;
}

div.stTextArea > div > div > textarea {
    background: #252540;
    color: white;
    border: 1px solid #444;
    border-radius: 8px;
}

div.stSelectbox > div > div > div {
    background: #252540;
    color: white;
    border: 1px solid #444;
    border-radius: 8px;
}

div[data-testid="stForm"] {
    background: #1a1a2e;
    padding: 1.5rem;
    border-radius: 12px;
    border: 1px solid #333;
}

div[data-testid="stMetric"] {
    background: #1a1a2e;
    padding: 1rem;
    border-radius: 8px;
    border-left: 3px solid #e50914;
}

div[data-testid="stExpander"] {
    background: #1a1a2e;
    border: 1px solid #333;
    border-radius: 8px;
}

div[data-baseweb="tab"] {
    background: #1a1a2e;
}

div[data-baseweb="tab"][aria-selected="true"] {
    background: #252540;
    border-bottom: 2px solid #e50914;
}

div.stSlider > div > div > div {
    background: #e50914;
}

div.stCheckbox > label > div > div {
    background: #e50914;
}
</style>
""", unsafe_allow_html=True)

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

def render_notification():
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

def render_video_grid(videos):
    if not videos:
        st.info('暂无视频')
        return
    
    user = get_current_user()
    
    for i in range(0, len(videos), 4):
        cols = st.columns(4)
        for j in range(4):
            if i + j < len(videos):
                video = videos[i + j]
                with cols[j]:
                    thumbnail_url = get_video_thumbnail(video.title)
                    st.markdown(f"""
                        <div style="
                            background: linear-gradient(135deg, #1e1e30 0%, #252540 100%);
                            border-radius: 12px;
                            padding: 0.75rem;
                            border: 1px solid #333;
                            margin-bottom: 0.5rem;
                        ">
                            <div style="
                                background: #2d2d44;
                                border-radius: 8px;
                                height: 120px;
                                margin-bottom: 0.5rem;
                                overflow: hidden;
                                position: relative;
                            ">
                                <img src="{thumbnail_url}" alt="{video.title}" style="
                                    width: 100%;
                                    height: 100%;
                                    object-fit: cover;
                                    border-radius: 8px;
                                " onError="this.style.display='none'; this.parentElement.innerHTML='<div style=\\'display:flex;align-items:center;justify-content:center;height:100%;font-size:2rem;color:#666;\\'>🎬</div>';">
                                <div style="
                                    position: absolute;
                                    bottom: 4px;
                                    right: 4px;
                                    background: rgba(0,0,0,0.7);
                                    padding: 2px 6px;
                                    border-radius: 4px;
                                    font-size: 0.7rem;
                                    color: white;
                                ">⭐ {video.rating:.1f}</div>
                            </div>
                            <div style="
                                font-weight: bold;
                                margin-bottom: 0.25rem;
                                white-space: nowrap;
                                overflow: hidden;
                                text-overflow: ellipsis;
                            ">{video.title}</div>
                            <div style="
                                display: flex;
                                justify-content: space-between;
                                font-size: 0.75rem;
                                color: #888;
                            ">
                                <span>{video.play_count}播放</span>
                                <span>{'剧集' if video.is_series else '电影'}</span>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    btn_cols = st.columns([2, 1])
                    with btn_cols[0]:
                        if st.button('播放', key=f'play_v_{video.id}', use_container_width=True):
                            set_selected_video(video.id)
                            set_page('player')
                            st.rerun()
                    
                    with btn_cols[1]:
                        if user:
                            is_fav = FavoriteService.is_favorite(user['id'], video.id)
                            fav_label = '已收藏' if is_fav else '收藏'
                            if st.button(fav_label, key=f'fav_v_{video.id}', use_container_width=True):
                                if is_fav:
                                    FavoriteService.remove_favorite(user['id'], video.id)
                                else:
                                    FavoriteService.add_favorite(user['id'], video.id)
                                st.rerun()

def render_home():
    st.subheader('🔍 搜索视频')
    col1, col2 = st.columns([4, 1])
    with col1:
        query = st.text_input('', placeholder='搜索电影、电视剧、演员...', key='home_search')
    with col2:
        if st.button('搜索', use_container_width=True, key='home_search_btn'):
            if query:
                set_search_query(query)
                set_page('search')
                st.rerun()
    
    categories = CategoryService.get_all_categories()
    
    st.subheader('📂 视频分类')
    all_cats = [{'id': None, 'name': '全部', 'icon': '🔥'}]
    for cat in categories:
        all_cats.append({'id': cat.id, 'name': cat.name, 'icon': cat.icon or '🎬'})
    
    selected_id = get_category()
    cat_cols = st.columns(len(all_cats))
    for i, cat in enumerate(all_cats):
        with cat_cols[i]:
            is_active = (selected_id is None and cat['id'] is None) or (selected_id == cat['id'])
            btn_type = 'primary' if is_active else 'secondary'
            if st.button(f"{cat['icon']} {cat['name']}", key=f'cat_{cat["id"] or 0}', use_container_width=True, type=btn_type):
                set_category(cat['id'])
                st.rerun()
    
    st.subheader('🔥 热门推荐')
    featured = VideoService.get_featured_videos(limit=5)
    if featured:
        if 'carousel_idx' not in st.session_state:
            st.session_state['carousel_idx'] = 0
        
        idx = st.session_state['carousel_idx']
        video = featured[idx % len(featured)]
        
        st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                border-radius: 12px;
                padding: 2rem;
                margin-bottom: 1rem;
            ">
                <h3 style="margin-bottom: 1rem;">{video.title}</h3>
                <p style="color: #a0a0b0;">{video.description[:150] if video.description else '暂无简介'}...</p>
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
            if st.button('▶️ 立即播放', key='carousel_play', use_container_width=True):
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
    
    search_query = get_search_query()
    selected_category = get_category()
    
    if search_query:
        st.subheader(f'🔍 搜索结果: "{search_query}"')
        videos = VideoService.search_videos(search_query, limit=12)
        render_video_grid(videos)
        
    elif selected_category:
        category = CategoryService.get_category_by_id(selected_category)
        if category:
            st.subheader(f'{category.icon} {category.name}')
            videos = VideoService.get_videos_by_category(selected_category, limit=12)
            render_video_grid(videos)
    else:
        st.subheader('🔥 热门视频')
        popular = VideoService.get_popular_videos(limit=12)
        render_video_grid(popular)
        
        st.subheader('⭐ 高分佳作')
        top_rated = VideoService.get_top_rated_videos(limit=12)
        render_video_grid(top_rated)

def render_login():
    st.subheader('🔐 用户登录')
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form('login_form'):
            username = st.text_input('用户名 / 邮箱')
            password = st.text_input('密码', type='password')
            
            if st.form_submit_button('登录', use_container_width=True):
                if not username or not password:
                    st.error('请填写用户名和密码')
                else:
                    success, message = login(username, password)
                    if success:
                        st.success(message)
                        set_page('home')
                        st.rerun()
                    else:
                        st.error(message)
        
        st.write('还没有账号？')
        if st.button('立即注册', use_container_width=True):
            set_page('register')
            st.rerun()
        
        st.markdown("""
        <div style="text-align: center; color: #666; margin-top: 2rem; font-size: 0.9rem;">
            <p>演示账号: demo / demo123</p>
            <p>管理员: admin / admin123</p>
        </div>
        """, unsafe_allow_html=True)

def render_register():
    st.subheader('📝 用户注册')
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form('register_form'):
            username = st.text_input('用户名 *')
            nickname = st.text_input('昵称（可选）')
            email = st.text_input('邮箱 *')
            password = st.text_input('密码 *', type='password')
            confirm_password = st.text_input('确认密码 *', type='password')
            
            if st.form_submit_button('注册', use_container_width=True):
                if not username or not email or not password:
                    st.error('请填写所有必填项')
                elif password != confirm_password:
                    st.error('两次输入的密码不一致')
                else:
                    success, message = register(username, email, password, nickname)
                    if success:
                        st.success(message)
                        set_page('home')
                        st.rerun()
                    else:
                        st.error(message)
        
        st.write('已有账号？')
        if st.button('立即登录', use_container_width=True):
            set_page('login')
            st.rerun()

def render_profile():
    user = get_current_user()
    
    st.subheader('👤 个人中心')
    
    st.markdown(f"""
        <div style="
            text-align: center;
            margin-bottom: 2rem;
        ">
            <div style="
                width: 80px;
                height: 80px;
                border-radius: 50%;
                background: linear-gradient(135deg, #e50914, #ff6b6b);
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 2rem;
                margin: 0 auto 1rem;
            ">👤</div>
            <div style="font-size: 1.5rem; font-weight: bold;">{user.get('nickname', user['username'])}</div>
            <div style="color: #888;">
                {'🔑 管理员' if user.get('role') == 'admin' else '👤 普通用户'}
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(['📝 基本信息', '🔐 修改密码', '📊 统计数据'])
    
    with tab1:
        with st.form('profile_form'):
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input('用户名', value=user['username'], disabled=True)
            with col2:
                new_nickname = st.text_input('昵称', value=user.get('nickname', ''))
            
            new_email = st.text_input('邮箱', value=user['email'])
            
            if st.form_submit_button('保存修改'):
                updates = {}
                if new_nickname and new_nickname != user.get('nickname'):
                    updates['nickname'] = new_nickname
                if new_email and new_email != user['email']:
                    existing = UserService.get_user_by_email(new_email)
                    if existing and existing.id != user['id']:
                        st.error('邮箱已被使用')
                    else:
                        updates['email'] = new_email
                
                if updates:
                    UserService.update_user(user['id'], **updates)
                    st.success('信息已更新')
                    st.rerun()
    
    with tab2:
        with st.form('password_form'):
            old_password = st.text_input('当前密码', type='password')
            new_password = st.text_input('新密码', type='password')
            confirm_password = st.text_input('确认新密码', type='password')
            
            if st.form_submit_button('修改密码'):
                if not old_password or not new_password or not confirm_password:
                    st.error('请填写所有字段')
                elif new_password != confirm_password:
                    st.error('两次输入的新密码不一致')
                else:
                    current_user = UserService.get_user_by_id(user['id'])
                    if verify_password(old_password, current_user.password_hash):
                        if len(new_password) < 6:
                            st.error('新密码长度至少6位')
                        else:
                            UserService.update_user(user['id'], password_hash=hash_password(new_password))
                            st.success('密码修改成功')
                    else:
                        st.error('当前密码不正确')
    
    with tab3:
        fav_count = FavoriteService.count_user_favorites(user['id'])
        history = WatchHistoryService.get_user_history(user['id'], limit=100)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric('收藏视频', f'{fav_count} 个')
        with col2:
            st.metric('观看记录', f'{len(history)} 条')
        with col3:
            st.metric('账户状态', '正常')
    
    if user.get('role') == 'admin':
        st.markdown('---')
        if st.button('🔧 进入管理后台', use_container_width=True):
            set_page('admin')
            st.rerun()

def render_player():
    video_id, episode_id = get_selected_video()
    
    if not video_id:
        st.warning('请先选择一个视频')
        set_page('home')
        st.rerun()
        return
    
    video = VideoService.get_video_by_id(video_id)
    if not video:
        st.error('视频不存在')
        set_page('home')
        st.rerun()
        return
    
    category = CategoryService.get_category_by_id(video.category_id)
    episodes = EpisodeService.get_episodes_by_video(video.id) if video.is_series else []
    
    VideoService.increment_play_count(video.id)
    
    st.subheader(f'🎬 {video.title}')
    
    st.markdown(f"""
        <div style="
            width: 100%;
            background: #000;
            border-radius: 8px;
            aspect-ratio: 16/9;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 4rem;
            margin-bottom: 1rem;
        ">🎬</div>
    """, unsafe_allow_html=True)
    
    st.markdown('### 播放器控制')
    pcol1, pcol2, pcol3, pcol4 = st.columns(4)
    
    player_state = get_player_state()
    
    with pcol1:
        is_playing = st.checkbox('播放', value=player_state.get('is_playing', False))
    with pcol2:
        volume = st.slider('音量', 0.0, 1.0, player_state.get('volume', 0.8), 0.1)
    with pcol3:
        speed = st.selectbox('播放速度', PLAYBACK_SPEEDS, index=PLAYBACK_SPEEDS.index(player_state.get('speed', 1.0)))
    with pcol4:
        quality = st.selectbox('清晰度', VIDEO_QUALITIES, index=VIDEO_QUALITIES.index(player_state.get('quality', '720p')))
    
    update_player_state(is_playing=is_playing, volume=volume, speed=speed, quality=quality)
    
    st.markdown('---')
    st.subheader('视频信息')
    
    meta_cols = st.columns(4)
    with meta_cols[0]:
        st.metric('评分', f'{video.rating:.1f} ⭐')
    with meta_cols[1]:
        st.metric('播放量', format_play_count(video.play_count))
    with meta_cols[2]:
        st.metric('时长', format_duration(video.duration))
    with meta_cols[3]:
        st.metric('年份', str(video.release_year) if video.release_year else '未知')
    
    if video.description:
        st.markdown('#### 简介')
        st.write(video.description)
    
    if video.director:
        st.write(f'**导演:** {video.director}')
    if video.actors:
        st.write(f'**演员:** {video.actors}')
    
    user = get_current_user()
    if user:
        is_fav = FavoriteService.is_favorite(user['id'], video.id)
        if st.button('💔 取消收藏' if is_fav else '❤️ 收藏视频', key='fav_detail'):
            if is_fav:
                FavoriteService.remove_favorite(user['id'], video.id)
            else:
                FavoriteService.add_favorite(user['id'], video.id)
            st.rerun()
    
    if video.is_series and episodes:
        st.markdown('---')
        st.subheader('📺 剧集列表')
        
        ep_cols = st.columns(6)
        for i, ep in enumerate(episodes):
            with ep_cols[i % 6]:
                is_active = episode_id == ep.id
                btn_type = 'primary' if is_active else 'secondary'
                if st.button(f'第{ep.episode_number}集', key=f'ep_{ep.id}', use_container_width=True, type=btn_type):
                    set_selected_video(video.id, ep.id)
                    st.rerun()
    
    st.markdown('---')
    st.subheader('💬 评论区')
    
    if user:
        with st.form('comment_form'):
            col_c1, col_c2 = st.columns([3, 1])
            with col_c1:
                comment_text = st.text_area('写下你的评论...', height=100)
            with col_c2:
                rating = st.slider('评分', 0.0, 5.0, 0.0, 0.5)
            
            if st.form_submit_button('发布评论'):
                if comment_text.strip():
                    CommentService.create_comment(user['id'], video.id, comment_text, rating)
                    st.success('评论发布成功！')
                    st.rerun()
                else:
                    st.warning('请输入评论内容')
    else:
        st.info('请先登录以发表评论')
    
    comments = CommentService.get_comments_by_video(video.id, limit=10)
    for comment in comments:
        c_user = UserService.get_user_by_id(comment.user_id)
        username = c_user.nickname if c_user and c_user.nickname else (c_user.username if c_user else '未知用户')
        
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
                    margin-bottom: 0.5rem;
                ">
                    <div style="
                        width: 30px;
                        height: 30px;
                        border-radius: 50%;
                        background: linear-gradient(135deg, #e50914, #ff6b6b);
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 0.8rem;
                        margin-right: 0.5rem;
                    ">{username[0] if username else '?'}</div>
                    <div style="font-weight: bold;">{username}</div>
                    <div style="margin-left: auto; color: #ffd700;">{rating_stars}</div>
                </div>
                <div style="color: #ccc;">{comment.content}</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown('---')
    if st.button('← 返回首页', use_container_width=True):
        set_page('home')
        st.rerun()

def render_history():
    user = get_current_user()
    
    st.subheader('📺 观看历史')
    
    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button('🗑️ 清空历史', use_container_width=True):
            WatchHistoryService.clear_user_history(user['id'])
            st.success('观看历史已清空')
            st.rerun()
    
    history = WatchHistoryService.get_user_history(user['id'], limit=100)
    
    if not history:
        st.info('暂无观看历史记录')
        if st.button('去首页看看'):
            set_page('home')
            st.rerun()
        return
    
    st.write(f'共 {len(history)} 条观看记录')
    
    grouped = {}
    for item in history:
        video_id = item.video_id
        if video_id not in grouped:
            video = VideoService.get_video_by_id(video_id)
            if video:
                grouped[video_id] = {
                    'video': video,
                    'progress': item.progress,
                    'time': item.watched_at
                }
    
    for video_id, data in grouped.items():
        video = data['video']
        progress = data['progress']
        watched_time = data['time']
        
        st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #1e1e30 0%, #252540 100%);
                border-radius: 12px;
                padding: 1rem;
                margin-bottom: 1rem;
                border: 1px solid #333;
            ">
                <div style="
                    height: 4px;
                    background: #333;
                    border-radius: 2px;
                    margin-bottom: 0.5rem;
                ">
                    <div style="
                        width: {progress}%;
                        height: 100%;
                        background: #e50914;
                        border-radius: 2px;
                    "></div>
                </div>
                <div style="
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                ">
                    <div>
                        <div style="font-weight: bold; font-size: 1.1rem;">{video.title}</div>
                        <div style="color: #888; font-size: 0.85rem;">
                            进度: {progress:.1f}% | {format_date(watched_time)}
                        </div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        btn_cols = st.columns([2, 1])
        with btn_cols[0]:
            if st.button('继续播放', key=f'play_hist_{video_id}', use_container_width=True):
                set_selected_video(video.id)
                set_page('player')
                st.rerun()
        
        with btn_cols[1]:
            is_fav = FavoriteService.is_favorite(user['id'], video.id)
            if st.button('已收藏' if is_fav else '收藏', key=f'fav_hist_{video_id}', use_container_width=True):
                if is_fav:
                    FavoriteService.remove_favorite(user['id'], video.id)
                else:
                    FavoriteService.add_favorite(user['id'], video.id)
                st.rerun()

def render_favorites():
    user = get_current_user()
    
    st.subheader('❤️ 我的收藏')
    
    favorites = FavoriteService.get_user_favorites(user['id'], limit=100)
    fav_count = FavoriteService.count_user_favorites(user['id'])
    
    st.write(f'共收藏 {fav_count} 个视频')
    
    if not favorites:
        st.info('暂无收藏的视频')
        if st.button('去首页看看'):
            set_page('home')
            st.rerun()
        return
    
    videos = []
    for fav in favorites:
        video = VideoService.get_video_by_id(fav.video_id)
        if video:
            videos.append(video)
    
    render_video_grid(videos)

def render_search():
    st.subheader('🔍 搜索视频')
    
    col1, col2 = st.columns([4, 1])
    with col1:
        query = st.text_input('', placeholder='搜索电影、电视剧、演员...', key='search_page_input')
    with col2:
        if st.button('搜索', use_container_width=True, key='search_page_btn'):
            if query:
                set_search_query(query)
                st.rerun()
    
    search_query = get_search_query() or query
    
    if not search_query:
        st.info('请输入搜索关键词')
        st.markdown("""
        ### 热门搜索建议
        - 科幻
        - 动作
        - 喜剧
        - 动漫
        - 纪录片
        """)
        return
    
    st.subheader(f'🔍 搜索结果: "{search_query}"')
    videos = VideoService.search_videos(search_query, limit=20)
    total = VideoService.count_search_results(search_query)
    
    st.write(f'找到 {total} 个相关视频')
    
    if not videos:
        st.info(f'没有找到与 "{search_query}" 相关的视频')
        return
    
    render_video_grid(videos)

def render_categories():
    categories = CategoryService.get_all_categories()
    selected_id = get_category()
    
    if not selected_id:
        cols = st.columns(3)
        for i, cat in enumerate(categories):
            video_count = VideoService.count_videos_by_category(cat.id)
            with cols[i % 3]:
                st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, #1e1e30 0%, #252540 100%);
                        border-radius: 12px;
                        padding: 2rem;
                        text-align: center;
                        border: 1px solid #333;
                    ">
                        <div style="font-size: 3rem; margin-bottom: 1rem;">{cat.icon}</div>
                        <div style="font-size: 1.2rem; font-weight: bold; margin-bottom: 0.5rem;">{cat.name}</div>
                        <div style="color: #888;">{video_count} 个视频</div>
                    </div>
                """, unsafe_allow_html=True)
                
                if st.button(f'进入 {cat.name}', key=f'enter_{cat.id}', use_container_width=True):
                    set_category(cat.id)
                    st.rerun()
        return
    
    category = CategoryService.get_category_by_id(selected_id)
    if not category:
        st.error('分类不存在')
        set_category(None)
        st.rerun()
        return
    
    col1, col2 = st.columns([4, 1])
    with col1:
        st.subheader(f'{category.icon} {category.name}')
    with col2:
        if st.button('← 返回分类列表', use_container_width=True):
            set_category(None)
            st.rerun()
    
    videos = VideoService.get_videos_by_category(selected_id, limit=20)
    total = VideoService.count_videos_by_category(selected_id)
    
    st.write(f'共 {total} 个视频')
    
    if not videos:
        st.info('该分类暂无视频')
        return
    
    render_video_grid(videos)

def render_admin():
    user = get_current_user()
    
    st.subheader('🔧 管理后台')
    
    tab1, tab2, tab3, tab4 = st.tabs([
        '📊 数据统计',
        '🎬 视频管理',
        '📚 分类管理',
        '👥 用户管理'
    ])
    
    with tab1:
        st.markdown('### 平台统计')
        
        col1, col2, col3, col4 = st.columns(4)
        
        total_users = UserService.count_users()
        total_videos = VideoService.count_all_videos()
        total_plays = VideoService.get_total_play_count()
        total_categories = len(CategoryService.get_all_categories())
        
        with col1:
            st.metric('注册用户', f'{total_users}')
        with col2:
            st.metric('视频总数', f'{total_videos}')
        with col3:
            st.metric('总播放量', format_play_count(total_plays))
        with col4:
            st.metric('分类数量', f'{total_categories}')
        
        st.markdown('---')
        st.markdown('### 热门视频 TOP 10')
        
        popular = VideoService.get_popular_videos(limit=10)
        if popular:
            for i, video in enumerate(popular, 1):
                st.markdown(f"""
                    <div style="
                        display: flex;
                        justify-content: space-between;
                        padding: 0.75rem;
                        background: #1e1e30;
                        border-radius: 8px;
                        margin-bottom: 0.5rem;
                    ">
                        <span>#{i} {video.title}</span>
                        <span style="color: #888;">{format_play_count(video.play_count)} 播放</span>
                    </div>
                """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown('### 视频管理')
        
        st.markdown('#### 添加新视频')
        with st.expander('展开添加视频表单'):
            categories = CategoryService.get_all_categories()
            category_options = {cat.name: cat.id for cat in categories}
            
            with st.form('add_video_form'):
                col1, col2 = st.columns(2)
                with col1:
                    title = st.text_input('标题 *')
                    description = st.text_area('简介')
                    selected_cat = st.selectbox('分类', list(category_options.keys()))
                    video_url = st.text_input('视频URL')
                
                with col2:
                    duration = st.number_input('时长（秒）', min_value=0, value=0)
                    director = st.text_input('导演')
                    actors = st.text_input('演员（逗号分隔）')
                    tags = st.text_input('标签（逗号分隔）')
                    release_year = st.number_input('上映年份', min_value=1900, max_value=2100, value=2024)
                
                col3, col4, col5 = st.columns(3)
                with col3:
                    is_featured = st.checkbox('精选推荐')
                with col4:
                    is_series = st.checkbox('是剧集')
                with col5:
                    total_episodes = st.number_input('总集数', min_value=1, value=1)
                
                if st.form_submit_button('添加视频'):
                    if not title:
                        st.error('请输入视频标题')
                    else:
                        category_id = category_options[selected_cat]
                        video = VideoService.create_video(
                            title=title,
                            description=description,
                            category_id=category_id,
                            video_url=video_url or '',
                            thumbnail='',
                            duration=duration,
                            director=director,
                            actors=actors,
                            tags=tags,
                            release_year=release_year,
                            is_featured=is_featured,
                            is_series=is_series,
                            total_episodes=total_episodes
                        )
                        st.success(f'视频 "{title}" 添加成功！')
        
        st.markdown('---')
        st.markdown('#### 视频列表')
        
        all_videos = VideoService.get_popular_videos(limit=50)
        
        if all_videos:
            for video in all_videos:
                with st.expander(f'{video.title} (ID: {video.id})'):
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.write(f'**评分:** {video.rating:.1f} | **播放量:** {format_play_count(video.play_count)}')
                        st.write(f'**导演:** {video.director or "未知"} | **年份:** {video.release_year or "未知"}')
                        if video.description:
                            st.write(f'**简介:** {video.description[:100]}...')
                    
                    with col2:
                        new_featured = st.checkbox('精选', value=video.is_featured, key=f'feat_{video.id}')
                        if new_featured != video.is_featured:
                            VideoService.update_video(video.id, is_featured=new_featured)
                            st.rerun()
                    
                    with col3:
                        if st.button('删除', key=f'del_vid_{video.id}', type='primary'):
                            VideoService.delete_video(video.id)
                            st.success('视频已删除')
                            st.rerun()
        else:
            st.info('暂无视频')
    
    with tab3:
        st.markdown('### 分类管理')
        
        st.markdown('#### 添加新分类')
        with st.form('add_category_form'):
            col1, col2, col3 = st.columns(3)
            with col1:
                cat_name = st.text_input('分类名称')
            with col2:
                cat_icon = st.text_input('图标（emoji）', value='🎬')
            with col3:
                cat_order = st.number_input('排序', min_value=0, value=0)
            
            if st.form_submit_button('添加分类'):
                if not cat_name:
                    st.error('请输入分类名称')
                else:
                    existing = CategoryService.get_category_by_name(cat_name)
                    if existing:
                        st.error('分类已存在')
                    else:
                        CategoryService.create_category(cat_name, cat_icon, cat_order)
                        st.success(f'分类 "{cat_name}" 添加成功！')
                        st.rerun()
        
        st.markdown('---')
        st.markdown('#### 分类列表')
        
        categories = CategoryService.get_all_categories()
        
        if categories:
            for cat in categories:
                video_count = VideoService.count_videos_by_category(cat.id)
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                
                with col1:
                    st.write(f'{cat.icon} **{cat.name}** ({video_count} 个视频)')
                with col2:
                    st.write(f'排序: {cat.sort_order}')
                with col3:
                    st.button('编辑', key=f'edit_cat_{cat.id}', disabled=True)
                with col4:
                    if video_count == 0:
                        if st.button('删除', key=f'del_cat_{cat.id}', type='primary'):
                            CategoryService.delete_category(cat.id)
                            st.success('分类已删除')
                            st.rerun()
                    else:
                        st.button('删除', key=f'del_cat_{cat.id}', disabled=True)
        else:
            st.info('暂无分类')
    
    with tab4:
        st.markdown('### 用户管理')
        
        users = UserService.get_all_users(limit=100)
        
        if users:
            for u in users:
                with st.expander(f'{u.nickname or u.username} (@{u.username})'):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write(f'**ID:** {u.id}')
                        st.write(f'**邮箱:** {u.email}')
                        st.write(f'**角色:** {"🔑 管理员" if u.role == "admin" else "👤 普通用户"}')
                    
                    with col2:
                        st.write(f'**注册时间:** {format_date(u.created_at)}')
                        st.write(f'**最后登录:** {format_date(u.last_login) or "从未登录"}')
                    
                    with col3:
                        if u.role != 'admin':
                            if st.button('设为管理员', key=f'promote_{u.id}'):
                                UserService.update_user(u.id, role='admin')
                                st.success('已设为管理员')
                                st.rerun()
                        else:
                            st.write('（无法操作管理员账号）')
        else:
            st.info('暂无用户')
    
    st.markdown('---')
    if st.button('← 返回首页', use_container_width=True):
        set_page('home')
        st.rerun()

def main():
    init_session()
    
    render_header()
    render_notification()
    
    current_page = get_page()
    
    page_routes = {
        'home': render_home,
        'login': render_login,
        'register': render_register,
        'profile': render_profile,
        'player': render_player,
        'history': render_history,
        'favorites': render_favorites,
        'search': render_search,
        'categories': render_categories,
        'admin': render_admin
    }
    
    render_func = page_routes.get(current_page, render_home)
    
    if current_page == 'admin' and not is_admin():
        st.error('您没有管理员权限')
        set_page('home')
        st.rerun()
        return
    
    if current_page in ['profile', 'history', 'favorites'] and not is_logged_in():
        st.warning('请先登录')
        set_page('login')
        st.rerun()
        return
    
    render_func()
    
    render_footer()

if __name__ == '__main__':
    main()
