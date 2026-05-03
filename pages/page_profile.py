import streamlit as st
from session import get_current_user, is_logged_in, set_page
from database import UserService
from utils import hash_password, verify_password
from components import render_notification

def render():
    if not is_logged_in():
        st.warning('请先登录')
        set_page('login')
        st.rerun()
        return
    
    user = get_current_user()
    
    st.markdown("""
        <style>
        .profile-container {
            max-width: 600px;
            margin: 2rem auto;
        }
        .profile-header {
            text-align: center;
            margin-bottom: 2rem;
        }
        .profile-avatar {
            width: 120px;
            height: 120px;
            border-radius: 50%;
            background: linear-gradient(135deg, #e50914, #ff6b6b);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 3rem;
            margin: 0 auto 1rem;
            box-shadow: 0 10px 30px rgba(229, 9, 20, 0.3);
        }
        .profile-name {
            font-size: 1.5rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }
        .profile-role {
            color: #888;
            font-size: 0.9rem;
        }
        .section-title {
            font-size: 1.2rem;
            font-weight: bold;
            margin: 1.5rem 0 1rem 0;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid #333;
        }
        </style>
    """, unsafe_allow_html=True)
    
    render_notification()
    
    st.markdown(f"""
        <div class="profile-header">
            <div class="profile-avatar">👤</div>
            <div class="profile-name">{user.get('nickname', user['username'])}</div>
            <div class="profile-role">
                {'🔑 管理员' if user.get('role') == 'admin' else '👤 普通用户'}
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(['📝 基本信息', '🔐 修改密码', '📊 统计数据'])
    
    with tab1:
        st.markdown('<div class="section-title">基本信息</div>', unsafe_allow_html=True)
        
        with st.form("profile_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input('用户名', value=user['username'])
            with col2:
                new_nickname = st.text_input('昵称', value=user.get('nickname', ''))
            
            new_email = st.text_input('邮箱', value=user['email'])
            
            submitted = st.form_submit_button('保存修改')
            
            if submitted:
                updates = {}
                if new_nickname and new_nickname != user.get('nickname'):
                    updates['nickname'] = new_nickname
                if new_email and new_email != user['email']:
                    existing = UserService.get_user_by_email(new_email)
                    if existing and existing.id != user['id']:
                        st.error('邮箱已被使用')
                    else:
                        updates['email'] = new_email
                
                if updates:
                    UserService.update_user(user['id'], **updates)
                    st.success('信息已更新')
                    st.rerun()
    
    with tab2:
        st.markdown('<div class="section-title">修改密码</div>', unsafe_allow_html=True)
        
        with st.form("password_form"):
            old_password = st.text_input('当前密码', type='password')
            new_password = st.text_input('新密码', type='password')
            confirm_password = st.text_input('确认新密码', type='password')
            
            submitted = st.form_submit_button('修改密码')
            
            if submitted:
                if not old_password or not new_password or not confirm_password:
                    st.error('请填写所有字段')
                elif new_password != confirm_password:
                    st.error('两次输入的新密码不一致')
                else:
                    current_user = UserService.get_user_by_id(user['id'])
                    if verify_password(old_password, current_user.password_hash):
                        if len(new_password) < 6:
                            st.error('新密码长度至少6位')
                        else:
                            UserService.update_user(
                                user['id'],
                                password_hash=hash_password(new_password)
                            )
                            st.success('密码修改成功')
                    else:
                        st.error('当前密码不正确')
    
    with tab3:
        st.markdown('<div class="section-title">账户统计</div>', unsafe_allow_html=True)
        
        from database import FavoriteService, WatchHistoryService
        
        fav_count = FavoriteService.count_user_favorites(user['id'])
        history = WatchHistoryService.get_user_history(user['id'], limit=100)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric('收藏视频', f"{fav_count} 个")
        with col2:
            st.metric('观看记录', f"{len(history)} 条")
        with col3:
            st.metric('账户状态', '正常')
        
        st.markdown(f"""
        <div style="margin-top: 2rem; padding: 1rem; background: #1a1a2e; border-radius: 8px;">
            <p><strong>注册时间:</strong> {user.get('created_at', '未知')}</p>
            <p><strong>最后登录:</strong> {user.get('last_login', '未知')}</p>
        </div>
        """, unsafe_allow_html=True)
    
    if user.get('role') == 'admin':
        st.markdown("---")
        if st.button('🔧 进入管理后台', use_container_width=True):
            set_page('admin')
            st.rerun()
