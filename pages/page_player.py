import streamlit as st
from session import (
    get_current_user, get_selected_video, is_logged_in,
    set_page, get_player_state, update_player_state
)
from database import (
    VideoService, EpisodeService, WatchHistoryService,
    FavoriteService, CommentService, CategoryService
)
from components import render_video_grid, render_comment
from utils import format_duration, format_play_count, generate_star_rating
from config import PLAYBACK_SPEEDS, VIDEO_QUALITIES

def render():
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
    episodes = []
    if video.is_series:
        episodes = EpisodeService.get_episodes_by_video(video.id)
    
    current_episode = None
    if episode_id:
        current_episode = EpisodeService.get_episode_by_id(episode_id)
    elif episodes:
        current_episode = episodes[0]
        episode_id = current_episode.id
    
    VideoService.increment_play_count(video.id)
    
    player_state = get_player_state()
    
    st.markdown("""
        <style>
        .player-container {
            margin-bottom: 2rem;
        }
        .player-video {
            width: 100%;
            background: #000;
            border-radius: 8px;
            overflow: hidden;
            aspect-ratio: 16/9;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 4rem;
        }
        .video-info-header {
            margin: 1.5rem 0;
        }
        .video-title-large {
            font-size: 2rem;
            font-weight: bold;
            margin-bottom: 1rem;
        }
        .video-meta-row {
            display: flex;
            gap: 1.5rem;
            color: #888;
            margin-bottom: 1rem;
            flex-wrap: wrap;
        }
        .section-divider {
            margin: 2rem 0;
            border-top: 1px solid #333;
        }
        .episode-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
            gap: 0.5rem;
            margin-top: 1rem;
        }
        .episode-item {
            padding: 0.75rem;
            background: #252540;
            border-radius: 6px;
            text-align: center;
            cursor: pointer;
            transition: all 0.2s;
        }
        .episode-item:hover {
            background: #e50914;
        }
        .episode-item.active {
            background: #e50914;
        }
        </style>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"""
            <div class="player-container">
                <div class="player-video">
                    🎬
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 播放器控制")
        pcol1, pcol2, pcol3, pcol4 = st.columns(4)
        
        with pcol1:
            is_playing = st.checkbox('播放', value=player_state.get('is_playing', False))
        with pcol2:
            volume = st.slider('音量', 0.0, 1.0, player_state.get('volume', 0.8), 0.1)
        with pcol3:
            speed = st.selectbox('播放速度', PLAYBACK_SPEEDS, index=PLAYBACK_SPEEDS.index(player_state.get('speed', 1.0)))
        with pcol4:
            quality = st.selectbox('清晰度', VIDEO_QUALITIES, index=VIDEO_QUALITIES.index(player_state.get('quality', '720p')))
        
        update_player_state(
            is_playing=is_playing,
            volume=volume,
            speed=speed,
            quality=quality
        )
        
        if is_logged_in():
            user = get_current_user()
            progress = WatchHistoryService.get_watch_progress(
                user['id'], video.id, episode_id
            )
            
            st.markdown(f"**当前观看进度:** {progress:.1f}%")
            
            if st.button('更新播放进度', key='update_progress'):
                new_progress = min(progress + 10, 100)
                WatchHistoryService.add_or_update_history(
                    user['id'], video.id, new_progress, episode_id
                )
                st.success(f"进度已更新到 {new_progress:.1f}%")
                st.rerun()
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        st.markdown(f'<div class="video-title-large">{video.title}</div>', unsafe_allow_html=True)
        
        if category:
            st.markdown(f"**分类:** {category.icon} {category.name}")
        
        st.markdown(f"""
            <div class="video-meta-row">
                <span>⭐ {video.rating:.1f} 分</span>
                <span>👁️ {format_play_count(video.play_count)} 播放</span>
                <span>⏱️ {format_duration(video.duration)}</span>
                <span>📅 {video.release_year or '未知'}</span>
            </div>
        """, unsafe_allow_html=True)
        
        if is_logged_in():
            user = get_current_user()
            is_fav = FavoriteService.is_favorite(user['id'], video.id)
            
            fav_col1, fav_col2 = st.columns([1, 4])
            with fav_col1:
                if st.button('💔 取消收藏' if is_fav else '❤️ 收藏', key='fav_btn_detail'):
                    if is_fav:
                        FavoriteService.remove_favorite(user['id'], video.id)
                    else:
                        FavoriteService.add_favorite(user['id'], video.id)
                    st.rerun()
        
        st.markdown("#### 简介")
        st.write(video.description or '暂无简介')
        
        if video.director:
            st.markdown(f"**导演:** {video.director}")
        if video.actors:
            st.markdown(f"**演员:** {video.actors}")
        if video.tags:
            st.markdown(f"**标签:** {video.tags}")
        
        if video.is_series and episodes:
            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
            st.markdown(f"### 📺 剧集列表 (共 {video.total_episodes} 集)")
            
            cols = st.columns(6)
            for i, ep in enumerate(episodes):
                with cols[i % 6]:
                    is_active = current_episode and ep.id == current_episode.id
                    btn_type = 'primary' if is_active else 'secondary'
                    if st.button(
                        f"第{ep.episode_number}集",
                        key=f'ep_{ep.id}',
                        use_container_width=True,
                        type=btn_type
                    ):
                        from session import set_selected_video
                        set_selected_video(video.id, ep.id)
                        st.rerun()
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown("### 💬 评论区")
        
        if is_logged_in():
            user = get_current_user()
            with st.form("comment_form"):
                col_c1, col_c2 = st.columns([3, 1])
                with col_c1:
                    comment_text = st.text_area('写下你的评论...', height=100)
                with col_c2:
                    rating = st.slider('评分', 0.0, 5.0, 0.0, 0.5)
                
                if st.form_submit_button('发布评论'):
                    if comment_text.strip():
                        CommentService.create_comment(
                            user['id'], video.id, comment_text, rating
                        )
                        st.success('评论发布成功！')
                        st.rerun()
                    else:
                        st.warning('请输入评论内容')
        else:
            st.info('请先登录以发表评论')
        
        comments = CommentService.get_comments_by_video(video.id, limit=20)
        comment_count = CommentService.count_comments_by_video(video.id)
        
        st.write(f"共 {comment_count} 条评论")
        
        for comment in comments:
            render_comment(comment)
    
    with col2:
        st.markdown("### 🔗 相关推荐")
        related = VideoService.get_related_videos(video.id, limit=10)
        
        if related:
            for rel in related:
                with st.container():
                    st.markdown(f"""
                        <div style="padding: 0.75rem; background: #1e1e30; border-radius: 8px; margin-bottom: 0.5rem; cursor: pointer;">
                            <div style="font-weight: bold; margin-bottom: 0.25rem;">{rel.title}</div>
                            <div style="color: #888; font-size: 0.85rem;">
                                ⭐ {rel.rating:.1f} | 👁️ {format_play_count(rel.play_count)}
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button('播放', key=f'rel_{rel.id}'):
                        from session import set_selected_video
                        set_selected_video(rel.id)
                        st.rerun()
        else:
            st.info('暂无相关推荐')
        
        st.markdown("---")
        if st.button('← 返回首页', use_container_width=True):
            set_page('home')
            st.rerun()
