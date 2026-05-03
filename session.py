import streamlit as st
from typing import Optional, Dict, Any
from utils import decode_token, generate_token
from database import UserService

SESSION_KEYS = {
    'user': 'current_user',
    'token': 'auth_token',
    'page': 'current_page',
    'video_id': 'selected_video_id',
    'episode_id': 'selected_episode_id',
    'category_id': 'selected_category_id',
    'search_query': 'search_query',
    'player_state': 'player_state',
    'notification': 'notification',
}

def init_session():
    for key in SESSION_KEYS.values():
        if key not in st.session_state:
            if key == 'current_page':
                st.session_state[key] = 'home'
            elif key == 'player_state':
                st.session_state[key] = {
                    'volume': 0.8,
                    'speed': 1.0,
                    'quality': '720p',
                    'is_playing': False,
                    'current_time': 0
                }
            elif key == 'notification':
                st.session_state[key] = None
            else:
                st.session_state[key] = None
    
    if 'auth_token' in st.session_state and st.session_state['auth_token']:
        payload = decode_token(st.session_state['auth_token'])
        if payload:
            user = UserService.get_user_by_id(payload['user_id'])
            if user:
                st.session_state['current_user'] = user.to_dict()
        else:
            st.session_state['current_user'] = None
            st.session_state['auth_token'] = None

def is_logged_in() -> bool:
    return st.session_state.get('current_user') is not None

def get_current_user() -> Optional[Dict]:
    return st.session_state.get('current_user')

def get_user_id() -> Optional[int]:
    user = get_current_user()
    return user['id'] if user else None

def is_admin() -> bool:
    user = get_current_user()
    return user is not None and user.get('role') == 'admin'

def login(username: str, password: str) -> tuple:
    from utils import verify_password
    
    user = UserService.get_user_by_username(username)
    if not user:
        user = UserService.get_user_by_email(username)
    
    if user and verify_password(password, user.password_hash):
        token = generate_token(user.id, user.role)
        UserService.update_last_login(user.id)
        
        st.session_state['current_user'] = user.to_dict()
        st.session_state['auth_token'] = token
        
        return True, "登录成功"
    else:
        return False, "用户名或密码错误"

def register(username: str, email: str, password: str, nickname: str = None) -> tuple:
    from utils import hash_password, validate_email, validate_username, validate_password
    
    if not validate_username(username):
        return False, "用户名格式不正确（3-50个字符，支持字母、数字、下划线和中文）"
    
    if not validate_email(email):
        return False, "邮箱格式不正确"
    
    is_valid, msg = validate_password(password)
    if not is_valid:
        return False, msg
    
    if UserService.get_user_by_username(username):
        return False, "用户名已存在"
    
    if UserService.get_user_by_email(email):
        return False, "邮箱已被注册"
    
    user = UserService.create_user(
        username=username,
        email=email,
        password_hash=hash_password(password),
        nickname=nickname or username
    )
    
    if user:
        token = generate_token(user.id, user.role)
        st.session_state['current_user'] = user.to_dict()
        st.session_state['auth_token'] = token
        return True, "注册成功"
    
    return False, "注册失败，请稍后重试"

def logout():
    st.session_state['current_user'] = None
    st.session_state['auth_token'] = None
    st.session_state['current_page'] = 'home'
    st.session_state['selected_video_id'] = None
    st.session_state['selected_episode_id'] = None

def set_page(page: str):
    st.session_state['current_page'] = page

def get_page() -> str:
    return st.session_state.get('current_page', 'home')

def set_selected_video(video_id: int, episode_id: int = None):
    st.session_state['selected_video_id'] = video_id
    st.session_state['selected_episode_id'] = episode_id

def get_selected_video() -> tuple:
    return (
        st.session_state.get('selected_video_id'),
        st.session_state.get('selected_episode_id')
    )

def set_category(category_id: int):
    st.session_state['selected_category_id'] = category_id
    st.session_state['search_query'] = None

def get_category() -> Optional[int]:
    return st.session_state.get('selected_category_id')

def set_search_query(query: str):
    st.session_state['search_query'] = query
    st.session_state['selected_category_id'] = None

def get_search_query() -> Optional[str]:
    return st.session_state.get('search_query')

def update_player_state(**kwargs):
    current = st.session_state.get('player_state', {})
    current.update(kwargs)
    st.session_state['player_state'] = current

def get_player_state() -> Dict:
    return st.session_state.get('player_state', {
        'volume': 0.8,
        'speed': 1.0,
        'quality': '720p',
        'is_playing': False,
        'current_time': 0
    })

def show_notification(message: str, type: str = 'info'):
    st.session_state['notification'] = {
        'message': message,
        'type': type
    }

def clear_notification():
    st.session_state['notification'] = None

def get_notification() -> Optional[Dict]:
    return st.session_state.get('notification')
