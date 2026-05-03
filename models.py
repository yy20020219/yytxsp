from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from config import DATABASE_CONFIG

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nickname = Column(String(50))
    avatar = Column(String(255))
    role = Column(String(20), default='user')
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    watch_history = relationship('WatchHistory', back_populates='user', cascade='all, delete-orphan')
    favorites = relationship('Favorite', back_populates='user', cascade='all, delete-orphan')
    comments = relationship('Comment', back_populates='user', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nickname': self.nickname,
            'avatar': self.avatar,
            'role': self.role,
            'created_at': self.created_at,
            'last_login': self.last_login
        }

class Category(Base):
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    icon = Column(String(50))
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    videos = relationship('Video', back_populates='category')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'icon': self.icon,
            'sort_order': self.sort_order,
            'created_at': self.created_at
        }

class Video(Base):
    __tablename__ = 'videos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    category_id = Column(Integer, ForeignKey('categories.id'))
    thumbnail = Column(String(255))
    video_url = Column(String(255))
    duration = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    play_count = Column(Integer, default=0)
    director = Column(String(100))
    actors = Column(Text)
    tags = Column(Text)
    release_year = Column(Integer)
    is_featured = Column(Boolean, default=False)
    is_series = Column(Boolean, default=False)
    total_episodes = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = relationship('Category', back_populates='videos')
    watch_history = relationship('WatchHistory', back_populates='video', cascade='all, delete-orphan')
    favorites = relationship('Favorite', back_populates='video', cascade='all, delete-orphan')
    comments = relationship('Comment', back_populates='video', cascade='all, delete-orphan')
    episodes = relationship('Episode', back_populates='video', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category_id': self.category_id,
            'thumbnail': self.thumbnail,
            'video_url': self.video_url,
            'duration': self.duration,
            'rating': self.rating,
            'rating_count': self.rating_count,
            'play_count': self.play_count,
            'director': self.director,
            'actors': self.actors,
            'tags': self.tags,
            'release_year': self.release_year,
            'is_featured': self.is_featured,
            'is_series': self.is_series,
            'total_episodes': self.total_episodes,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

class Episode(Base):
    __tablename__ = 'episodes'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(Integer, ForeignKey('videos.id'), nullable=False)
    episode_number = Column(Integer, nullable=False)
    title = Column(String(200))
    video_url = Column(String(255))
    duration = Column(Integer, default=0)
    thumbnail = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    video = relationship('Video', back_populates='episodes')
    
    def to_dict(self):
        return {
            'id': self.id,
            'video_id': self.video_id,
            'episode_number': self.episode_number,
            'title': self.title,
            'video_url': self.video_url,
            'duration': self.duration,
            'thumbnail': self.thumbnail,
            'created_at': self.created_at
        }

class WatchHistory(Base):
    __tablename__ = 'watch_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    video_id = Column(Integer, ForeignKey('videos.id'), nullable=False)
    episode_id = Column(Integer, ForeignKey('episodes.id'))
    progress = Column(Float, default=0.0)
    watched_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='watch_history')
    video = relationship('Video', back_populates='watch_history')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'video_id': self.video_id,
            'episode_id': self.episode_id,
            'progress': self.progress,
            'watched_at': self.watched_at
        }

class Favorite(Base):
    __tablename__ = 'favorites'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    video_id = Column(Integer, ForeignKey('videos.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='favorites')
    video = relationship('Video', back_populates='favorites')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'video_id': self.video_id,
            'created_at': self.created_at
        }

class Comment(Base):
    __tablename__ = 'comments'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    video_id = Column(Integer, ForeignKey('videos.id'), nullable=False)
    content = Column(Text, nullable=False)
    rating = Column(Float, default=0.0)
    is_approved = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='comments')
    video = relationship('Video', back_populates='comments')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'video_id': self.video_id,
            'content': self.content,
            'rating': self.rating,
            'is_approved': self.is_approved,
            'created_at': self.created_at
        }

engine = create_engine(f'sqlite:///{DATABASE_CONFIG["path"]}', echo=DATABASE_CONFIG['echo'])
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    import os
    data_dir = os.path.dirname(DATABASE_CONFIG['path'])
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
