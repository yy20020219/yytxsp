import streamlit as st
from session import set_category, get_category, set_page, set_selected_video
from database import CategoryService, VideoService
from components import render_video_grid
from config import PAGINATION_CONFIG

def render():
    st.markdown("""
        <style>
        .categories-title {
            font-size: 1.8rem;
            font-weight: bold;
            margin-bottom: 1.5rem;
        }
        .category-card {
            background: linear-gradient(135deg, #1e1e30 0%, #252540 100%);
            border-radius: 12px;
            padding: 2rem;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s;
            border: 1px solid #333;
        }
        .category-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(229, 9, 20, 0.2);
            border-color: #e50914;
        }
        .category-icon {
            font-size: 3rem;
            margin-bottom: 1rem;
        }
        .category-name {
            font-size: 1.2rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="categories-title">📚 视频分类</div>', unsafe_allow_html=True)
    
    categories = CategoryService.get_all_categories()
    
    selected_id = get_category()
    
    if not selected_id:
        cols = st.columns(3)
        for i, cat in enumerate(categories):
            video_count = VideoService.count_videos_by_category(cat.id)
            with cols[i % 3]:
                st.markdown(f"""
                    <div class="category-card" id="cat_{cat.id}">
                        <div class="category-icon">{cat.icon}</div>
                        <div class="category-name">{cat.name}</div>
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
        st.markdown(f"### {category.icon} {category.name}")
    with col2:
        if st.button('← 返回分类列表', use_container_width=True):
            set_category(None)
            st.rerun()
    
    if 'category_page' not in st.session_state:
        st.session_state['category_page'] = 1
    
    page = st.session_state['category_page']
    per_page = PAGINATION_CONFIG['videos_per_page']
    
    total = VideoService.count_videos_by_category(selected_id)
    total_pages = max(1, (total + per_page - 1) // per_page)
    
    videos = VideoService.get_videos_by_category(
        selected_id,
        skip=(page - 1) * per_page,
        limit=per_page
    )
    
    st.write(f"共 {total} 个视频")
    
    if not videos:
        st.info('该分类暂无视频')
        return
    
    render_video_grid(videos, columns=4, key_prefix=f'cat_{selected_id}_{page}')
    
    if total_pages > 1:
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if page > 1:
                if st.button('◀ 上一页', key='cat_prev'):
                    st.session_state['category_page'] = page - 1
                    st.rerun()
        
        with col2:
            st.write(f"第 {page} 页 / 共 {total_pages} 页")
        
        with col3:
            if page < total_pages:
                if st.button('下一页 ▶', key='cat_next'):
                    st.session_state['category_page'] = page + 1
                    st.rerun()
