import streamlit as st
from database import VideoService, CategoryService
from components import (
    render_carousel, render_video_grid, render_category_nav,
    render_search_bar
)
from session import get_category, get_search_query

def render():
    st.markdown("""
        <style>
        .section-header {
            font-size: 1.5rem;
            font-weight: bold;
            margin: 2rem 0 1rem 0;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid #e50914;
        }
        </style>
    """, unsafe_allow_html=True)
    
    render_search_bar()
    
    categories = CategoryService.get_all_categories()
    render_category_nav(categories)
    
    featured_videos = VideoService.get_featured_videos(limit=10)
    if featured_videos:
        st.markdown('<div class="section-header">🔥 精彩推荐</div>', unsafe_allow_html=True)
        render_carousel(featured_videos)
    
    selected_category = get_category()
    search_query = get_search_query()
    
    if search_query:
        st.markdown(f'<div class="section-header">🔍 搜索结果: "{search_query}"</div>', unsafe_allow_html=True)
        videos = VideoService.search_videos(search_query, limit=20)
        total = VideoService.count_search_results(search_query)
        
        if videos:
            st.write(f"找到 {total} 个相关视频")
            render_video_grid(videos, columns=4, key_prefix='search')
        else:
            st.info("没有找到相关视频")
            
    elif selected_category:
        category = CategoryService.get_category_by_id(selected_category)
        if category:
            st.markdown(f'<div class="section-header">{category.icon} {category.name}</div>', unsafe_allow_html=True)
            videos = VideoService.get_videos_by_category(selected_category, limit=20)
            total = VideoService.count_videos_by_category(selected_category)
            
            if videos:
                st.write(f"共 {total} 个视频")
                render_video_grid(videos, columns=4, key_prefix=f'cat_{selected_category}')
            else:
                st.info("该分类暂无视频")
    else:
        st.markdown('<div class="section-header">🔥 热门推荐</div>', unsafe_allow_html=True)
        popular_videos = VideoService.get_popular_videos(limit=12)
        if popular_videos:
            render_video_grid(popular_videos, columns=4, key_prefix='popular')
        
        st.markdown('<div class="section-header">⭐ 高分佳作</div>', unsafe_allow_html=True)
        top_rated_videos = VideoService.get_top_rated_videos(limit=12)
        if top_rated_videos:
            render_video_grid(top_rated_videos, columns=4, key_prefix='toprated')
