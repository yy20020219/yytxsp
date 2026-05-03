import streamlit as st
from config import STREAMLIT_CONFIG
from session import init_session, get_page, set_page, is_logged_in, is_admin
from components import render_header, render_footer, render_notification
from pages import (
    render_home,
    render_login,
    render_register,
    render_profile,
    render_player,
    render_history,
    render_favorites,
    render_search,
    render_categories,
    render_admin
)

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
    
    div[data-testid="stVerticalBlock"] > div {
        gap: 0.5rem;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #e50914, #ff6b6b);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        background: linear-gradient(90deg, #ff1a1a, #ff8080);
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(229, 9, 20, 0.3);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    .stTextInput > div > div > input {
        background: #252540;
        color: white;
        border: 1px solid #333;
        border-radius: 8px;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #e50914;
        box-shadow: 0 0 0 2px rgba(229, 9, 20, 0.2);
    }
    
    .stTextArea > div > div > textarea {
        background: #252540;
        color: white;
        border: 1px solid #333;
        border-radius: 8px;
    }
    
    .stSelectbox > div > div > div {
        background: #252540;
        color: white;
        border: 1px solid #333;
        border-radius: 8px;
    }
    
    .stSlider > div > div > div {
        background: #e50914;
    }
    
    .stSlider > div > div > div > div {
        background: #e50914;
    }
    
    .stCheckbox > label > div > div {
        background: #e50914;
    }
    
    .stTabs > div > div > div {
        background: #1a1a2e;
    }
    
    .stTabs > div > div > div[aria-selected="true"] {
        background: linear-gradient(135deg, #1e1e30 0%, #252540 100%);
        border-bottom: 2px solid #e50914;
    }
    
    .stExpander {
        background: #1a1a2e;
        border: 1px solid #333;
        border-radius: 8px;
    }
    
    .stMetric {
        background: #1a1a2e;
        padding: 1rem;
        border-radius: 8px;
        border-left: 3px solid #e50914;
    }
    
    div[data-testid="stForm"] {
        background: #1a1a2e;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #333;
    }
    
    .stSuccess {
        background: linear-gradient(135deg, #1e3a1e 0%, #2a4a2a 100%);
        border: 1px solid #4ade80;
        color: #4ade80;
    }
    
    .stError {
        background: linear-gradient(135deg, #3a1e1e 0%, #4a2a2a 100%);
        border: 1px solid #f87171;
        color: #f87171;
    }
    
    .stWarning {
        background: linear-gradient(135deg, #3a3a1e 0%, #4a4a2a 100%);
        border: 1px solid #facc15;
        color: #facc15;
    }
    
    .stInfo {
        background: linear-gradient(135deg, #1e2a3a 0%, #2a3a4a 100%);
        border: 1px solid #60a5fa;
        color: #60a5fa;
    }
    </style>
""", unsafe_allow_html=True)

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
    
    try:
        render_func()
    except Exception as e:
        st.error(f'页面加载出错: {str(e)}')
        st.button('返回首页', on_click=lambda: set_page('home'))
    
    render_footer()

if __name__ == '__main__':
    main()
