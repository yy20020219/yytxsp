import streamlit as st
from session import get_current_user, is_logged_in, set_page, set_selected_video
from database import WatchHistoryService, VideoService
from components import render_video_card
from utils import format_date

def render():
    if not is_logged_in():
        st.warning('请先登录')
        set_page('login')
        st.rerun()
        return
    
    user = get_current_user()
    
    st.markdown("""
        <style>
        .history-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.5rem;
        }
        .history-title {
            font-size: 1.8rem;
            font-weight: bold;
        }
        </style>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.markdown('<div class="history-title">📺 观看历史</div>', unsafe_allow_html=True)
    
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
    
    st.write(f"共 {len(history)} 条观看记录")
    
    grouped_history = {}
    for item in history:
        video_id = item.video_id
        if video_id not in grouped_history:
            video = VideoService.get_video_by_id(video_id)
            if video:
                grouped_history[video_id] = {
                    'video': video,
                    'latest_progress': item.progress,
                    'latest_time': item.watched_at
                }
    
    videos_to_show = [g['video'] for g in grouped_history.values()]
    
    if videos_to_show:
        cols = st.columns(4)
        for i, (video_id, data) in enumerate(grouped_history.items()):
            video = data['video']
            progress = data['latest_progress']
            watched_time = data['latest_time']
            
            with cols[i % 4]:
                st.markdown(f"""
                    <div style="position: relative;">
                        <div style="height: 4px; background: #333; border-radius: 2px; margin-bottom: 0.5rem;">
                            <div style="width: {progress}%; height: 100%; background: #e50914; border-radius: 2px;"></div>
                        </div>
                        <div style="color: #888; font-size: 0.8rem; margin-bottom: 0.5rem;">
                            进度: {progress:.1f}% | {format_date(watched_time)}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                render_video_card(video, key_prefix=f'hist_{i}')
    else:
        st.info('暂无有效的观看历史记录')
