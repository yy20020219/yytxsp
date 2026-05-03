import streamlit as st
from session import login, set_page
from components import render_notification

def render():
    st.markdown("""
        <style>
        .login-container {
            max-width: 400px;
            margin: 2rem auto;
            padding: 2rem;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            border-radius: 16px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.5);
        }
        .login-title {
            text-align: center;
            font-size: 2rem;
            font-weight: bold;
            margin-bottom: 2rem;
            background: linear-gradient(90deg, #e50914, #ff6b6b);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        </style>
    """, unsafe_allow_html=True)
    
    render_notification()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="login-title">🔐 用户登录</div>', unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input('用户名 / 邮箱')
            password = st.text_input('密码', type='password')
            
            submitted = st.form_submit_button('登录', use_container_width=True)
            
            if submitted:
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
        
        st.markdown("---")
        
        st.write("还没有账号？")
        if st.button('立即注册', use_container_width=True):
            set_page('register')
            st.rerun()
        
        st.markdown("""
        <div style="text-align: center; color: #666; margin-top: 2rem; font-size: 0.9rem;">
            <p>演示账号: demo / demo123</p>
            <p>管理员: admin / admin123</p>
        </div>
        """, unsafe_allow_html=True)
