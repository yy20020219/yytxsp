import streamlit as st
from session import get_current_user, is_logged_in, set_page
from database import FavoriteService, VideoService
from components import render_video_card

def render():
    if not is_logged_in():
        st.warning('请先登录')
        set_page('login')
        st.rerun()
        return
    
    user = get_current_user()
    
    st.markdown("""
        <style>
        .favorites-title {
            font-size: 1.8rem;
            font-weight: bold;
            margin-bottom: 1.5rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="favorites-title">❤️ 我的收藏</div>', unsafe_allow_html=True)
    
    favorites = FavoriteService.get_user_favorites(user['id'], limit=100)
    fav_count = FavoriteService.count_user_favorites(user['id'])
    
    st.write(f"共收藏 {fav_count} 个视频")
    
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
    
    if videos:
        cols = st.columns(4)
        for i, video in enumerate(videos):
            with cols[i % 4]:
                render_video_card(video, key_prefix=f'fav_{i}')
    else:
        st.info('收藏的视频已不存在')
