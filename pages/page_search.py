import streamlit as st
from session import get_search_query, set_search_query, set_page, set_selected_video
from database import VideoService, CategoryService
from components import render_video_grid, render_search_bar
from config import PAGINATION_CONFIG

def render():
    st.markdown("""
        <style>
        .search-title {
            font-size: 1.8rem;
            font-weight: bold;
            margin-bottom: 1.5rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="search-title">🔍 搜索视频</div>', unsafe_allow_html=True)
    
    query = render_search_bar()
    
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
    
    if 'search_page' not in st.session_state:
        st.session_state['search_page'] = 1
    
    page = st.session_state['search_page']
    per_page = PAGINATION_CONFIG['videos_per_page']
    
    total = VideoService.count_search_results(search_query)
    total_pages = max(1, (total + per_page - 1) // per_page)
    
    videos = VideoService.search_videos(search_query, skip=(page - 1) * per_page, limit=per_page)
    
    st.markdown(f"#### 搜索 \"{search_query}\" 的结果:")
    st.write(f"找到 {total} 个相关视频")
    
    if not videos:
        st.info(f'没有找到与 "{search_query}" 相关的视频')
        return
    
    render_video_grid(videos, columns=4, key_prefix=f'search_{page}')
    
    if total_pages > 1:
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if page > 1:
                if st.button('◀ 上一页', key='search_prev'):
                    st.session_state['search_page'] = page - 1
                    st.rerun()
        
        with col2:
            st.write(f"第 {page} 页 / 共 {total_pages} 页")
        
        with col3:
            if page < total_pages:
                if st.button('下一页 ▶', key='search_next'):
                    st.session_state['search_page'] = page + 1
                    st.rerun()
