import streamlit as st
from session import get_current_user, is_logged_in, is_admin, set_page
from database import (
    UserService, CategoryService, VideoService, EpisodeService,
    CommentService
)
from utils import format_play_count, format_date

def render():
    if not is_logged_in():
        st.warning('请先登录')
        set_page('login')
        st.rerun()
        return
    
    if not is_admin():
        st.error('您没有管理员权限')
        set_page('home')
        st.rerun()
        return
    
    st.markdown("""
        <style>
        .admin-title {
            font-size: 2rem;
            font-weight: bold;
            margin-bottom: 1.5rem;
            background: linear-gradient(90deg, #e50914, #ff6b6b);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .stat-card {
            background: linear-gradient(135deg, #1e1e30 0%, #252540 100%);
            border-radius: 12px;
            padding: 1.5rem;
            text-align: center;
            border-left: 4px solid #e50914;
        }
        .stat-value {
            font-size: 2rem;
            font-weight: bold;
            color: #e50914;
        }
        .stat-label {
            color: #888;
            margin-top: 0.5rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="admin-title">🔧 管理后台</div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        '📊 数据统计',
        '🎬 视频管理',
        '📚 分类管理',
        '👥 用户管理',
        '💬 评论管理'
    ])
    
    with tab1:
        st.markdown("### 平台统计")
        
        col1, col2, col3, col4 = st.columns(4)
        
        total_users = UserService.count_users()
        total_videos = VideoService.count_all_videos()
        total_plays = VideoService.get_total_play_count()
        total_categories = len(CategoryService.get_all_categories())
        
        with col1:
            st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{total_users}</div>
                    <div class="stat-label">注册用户</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{total_videos}</div>
                    <div class="stat-label">视频总数</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{format_play_count(total_plays)}</div>
                    <div class="stat-label">总播放量</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{total_categories}</div>
                    <div class="stat-label">分类数量</div>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 热门视频 TOP 10")
        
        popular = VideoService.get_popular_videos(limit=10)
        if popular:
            for i, video in enumerate(popular, 1):
                st.markdown(f"""
                    <div style="display: flex; justify-content: space-between; padding: 0.75rem; background: #1e1e30; border-radius: 8px; margin-bottom: 0.5rem;">
                        <span>#{i} {video.title}</span>
                        <span style="color: #888;">{format_play_count(video.play_count)} 播放</span>
                    </div>
                """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown("### 视频管理")
        
        st.markdown("#### 添加新视频")
        with st.expander("展开添加视频表单"):
            categories = CategoryService.get_all_categories()
            category_options = {cat.name: cat.id for cat in categories}
            
            with st.form("add_video_form"):
                col1, col2 = st.columns(2)
                with col1:
                    title = st.text_input('标题 *')
                    description = st.text_area('简介')
                    selected_cat = st.selectbox('分类', list(category_options.keys()))
                    video_url = st.text_input('视频URL')
                    thumbnail = st.text_input('缩略图URL')
                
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
                            thumbnail=thumbnail or '',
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
        
        st.markdown("---")
        st.markdown("#### 视频列表")
        
        all_videos = VideoService.get_popular_videos(limit=50)
        
        if all_videos:
            for video in all_videos:
                with st.expander(f"{video.title} (ID: {video.id})"):
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.write(f"**评分:** {video.rating:.1f} | **播放量:** {format_play_count(video.play_count)}")
                        st.write(f"**导演:** {video.director or '未知'} | **年份:** {video.release_year or '未知'}")
                        if video.description:
                            st.write(f"**简介:** {video.description[:100]}...")
                    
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
        st.markdown("### 分类管理")
        
        st.markdown("#### 添加新分类")
        with st.form("add_category_form"):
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
        
        st.markdown("---")
        st.markdown("#### 分类列表")
        
        categories = CategoryService.get_all_categories()
        
        if categories:
            for cat in categories:
                video_count = VideoService.count_videos_by_category(cat.id)
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                
                with col1:
                    st.write(f"{cat.icon} **{cat.name}** ({video_count} 个视频)")
                with col2:
                    st.write(f"排序: {cat.sort_order}")
                with col3:
                    if st.button('编辑', key=f'edit_cat_{cat.id}'):
                        st.info('编辑功能开发中...')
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
        st.markdown("### 用户管理")
        
        users = UserService.get_all_users(limit=100)
        
        if users:
            for user in users:
                with st.expander(f"{user.nickname or user.username} (@{user.username})"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write(f"**ID:** {user.id}")
                        st.write(f"**邮箱:** {user.email}")
                        st.write(f"**角色:** {'🔑 管理员' if user.role == 'admin' else '👤 普通用户'}")
                    
                    with col2:
                        st.write(f"**注册时间:** {format_date(user.created_at)}")
                        st.write(f"**最后登录:** {format_date(user.last_login) or '从未登录'}")
                    
                    with col3:
                        if user.role != 'admin':
                            if st.button('设为管理员', key=f'promote_{user.id}'):
                                UserService.update_user(user.id, role='admin')
                                st.success('已设为管理员')
                                st.rerun()
                        else:
                            st.write('（无法操作管理员账号）')
        else:
            st.info('暂无用户')
    
    with tab5:
        st.markdown("### 评论管理")
        
        st.write("最近评论（显示前50条）")
        
        st.markdown("---")
        
        if st.button('← 返回首页', use_container_width=True):
            set_page('home')
            st.rerun()
