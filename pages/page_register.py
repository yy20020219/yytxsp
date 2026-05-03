import streamlit as st
from session import register, set_page
from components import render_notification

def render():
    st.markdown("""
        <style>
        .register-container {
            max-width: 400px;
            margin: 2rem auto;
            padding: 2rem;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            border-radius: 16px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.5);
        }
        .register-title {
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
        st.markdown('<div class="register-title">📝 用户注册</div>', unsafe_allow_html=True)
        
        with st.form("register_form"):
            username = st.text_input('用户名 *')
            nickname = st.text_input('昵称（可选）')
            email = st.text_input('邮箱 *')
            password = st.text_input('密码 *', type='password')
            confirm_password = st.text_input('确认密码 *', type='password')
            
            submitted = st.form_submit_button('注册', use_container_width=True)
            
            if submitted:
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
        
        st.markdown("---")
        
        st.write("已有账号？")
        if st.button('立即登录', use_container_width=True):
            set_page('login')
            st.rerun()
