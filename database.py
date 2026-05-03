from contextlib import contextmanager
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_, func
from models import (
    User, Category, Video, Episode, WatchHistory, Favorite, Comment,
    SessionLocal, init_db
)

@contextmanager
def get_session() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def initialize_database():
    init_db()

class UserService:
    @staticmethod
    def create_user(username: str, email: str, password_hash: str, nickname: str = None) -> User:
        with get_session() as db:
            user = User(
                username=username,
                email=email,
                password_hash=password_hash,
                nickname=nickname or username
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        with get_session() as db:
            return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[User]:
        with get_session() as db:
            return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def get_user_by_email(email: str) -> Optional[User]:
        with get_session() as db:
            return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def update_user(user_id: int, **kwargs) -> Optional[User]:
        with get_session() as db:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                for key, value in kwargs.items():
                    if hasattr(user, key):
                        setattr(user, key, value)
                db.commit()
                db.refresh(user)
            return user
    
    @staticmethod
    def update_last_login(user_id: int):
        with get_session() as db:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user.last_login = datetime.utcnow()
                db.commit()
    
    @staticmethod
    def get_all_users(skip: int = 0, limit: int = 100) -> List[User]:
        with get_session() as db:
            return db.query(User).offset(skip).limit(limit).all()
    
    @staticmethod
    def count_users() -> int:
        with get_session() as db:
            return db.query(func.count(User.id)).scalar()

class CategoryService:
    @staticmethod
    def create_category(name: str, icon: str = None, sort_order: int = 0) -> Category:
        with get_session() as db:
            category = Category(name=name, icon=icon, sort_order=sort_order)
            db.add(category)
            db.commit()
            db.refresh(category)
            return category
    
    @staticmethod
    def get_all_categories() -> List[Category]:
        with get_session() as db:
            return db.query(Category).order_by(Category.sort_order).all()
    
    @staticmethod
    def get_category_by_id(category_id: int) -> Optional[Category]:
        with get_session() as db:
            return db.query(Category).filter(Category.id == category_id).first()
    
    @staticmethod
    def get_category_by_name(name: str) -> Optional[Category]:
        with get_session() as db:
            return db.query(Category).filter(Category.name == name).first()
    
    @staticmethod
    def update_category(category_id: int, **kwargs) -> Optional[Category]:
        with get_session() as db:
            category = db.query(Category).filter(Category.id == category_id).first()
            if category:
                for key, value in kwargs.items():
                    if hasattr(category, key):
                        setattr(category, key, value)
                db.commit()
                db.refresh(category)
            return category
    
    @staticmethod
    def delete_category(category_id: int) -> bool:
        with get_session() as db:
            category = db.query(Category).filter(Category.id == category_id).first()
            if category:
                db.delete(category)
                db.commit()
                return True
            return False

class VideoService:
    @staticmethod
    def create_video(
        title: str, description: str, category_id: int,
        video_url: str, thumbnail: str = None, duration: int = 0,
        director: str = None, actors: str = None, tags: str = None,
        release_year: int = None, is_featured: bool = False,
        is_series: bool = False, total_episodes: int = 1
    ) -> Video:
        with get_session() as db:
            video = Video(
                title=title,
                description=description,
                category_id=category_id,
                video_url=video_url,
                thumbnail=thumbnail,
                duration=duration,
                director=director,
                actors=actors,
                tags=tags,
                release_year=release_year,
                is_featured=is_featured,
                is_series=is_series,
                total_episodes=total_episodes
            )
            db.add(video)
            db.commit()
            db.refresh(video)
            return video
    
    @staticmethod
    def get_video_by_id(video_id: int) -> Optional[Video]:
        with get_session() as db:
            return db.query(Video).filter(Video.id == video_id).first()
    
    @staticmethod
    def get_featured_videos(limit: int = 10) -> List[Video]:
        with get_session() as db:
            return db.query(Video).filter(Video.is_featured == True).order_by(desc(Video.created_at)).limit(limit).all()
    
    @staticmethod
    def get_popular_videos(limit: int = 20) -> List[Video]:
        with get_session() as db:
            return db.query(Video).order_by(desc(Video.play_count)).limit(limit).all()
    
    @staticmethod
    def get_top_rated_videos(limit: int = 20) -> List[Video]:
        with get_session() as db:
            return db.query(Video).order_by(desc(Video.rating)).limit(limit).all()
    
    @staticmethod
    def get_videos_by_category(category_id: int, skip: int = 0, limit: int = 20) -> List[Video]:
        with get_session() as db:
            return db.query(Video).filter(Video.category_id == category_id).order_by(desc(Video.created_at)).offset(skip).limit(limit).all()
    
    @staticmethod
    def search_videos(query: str, skip: int = 0, limit: int = 20) -> List[Video]:
        with get_session() as db:
            search_term = f"%{query}%"
            return db.query(Video).filter(
                or_(
                    Video.title.like(search_term),
                    Video.description.like(search_term),
                    Video.director.like(search_term),
                    Video.actors.like(search_term),
                    Video.tags.like(search_term)
                )
            ).offset(skip).limit(limit).all()
    
    @staticmethod
    def count_videos_by_category(category_id: int) -> int:
        with get_session() as db:
            return db.query(func.count(Video.id)).filter(Video.category_id == category_id).scalar()
    
    @staticmethod
    def count_search_results(query: str) -> int:
        with get_session() as db:
            search_term = f"%{query}%"
            return db.query(func.count(Video.id)).filter(
                or_(
                    Video.title.like(search_term),
                    Video.description.like(search_term),
                    Video.director.like(search_term),
                    Video.actors.like(search_term),
                    Video.tags.like(search_term)
                )
            ).scalar()
    
    @staticmethod
    def increment_play_count(video_id: int):
        with get_session() as db:
            video = db.query(Video).filter(Video.id == video_id).first()
            if video:
                video.play_count += 1
                db.commit()
    
    @staticmethod
    def update_video(video_id: int, **kwargs) -> Optional[Video]:
        with get_session() as db:
            video = db.query(Video).filter(Video.id == video_id).first()
            if video:
                for key, value in kwargs.items():
                    if hasattr(video, key):
                        setattr(video, key, value)
                db.commit()
                db.refresh(video)
            return video
    
    @staticmethod
    def delete_video(video_id: int) -> bool:
        with get_session() as db:
            video = db.query(Video).filter(Video.id == video_id).first()
            if video:
                db.delete(video)
                db.commit()
                return True
            return False
    
    @staticmethod
    def get_related_videos(video_id: int, limit: int = 10) -> List[Video]:
        with get_session() as db:
            video = db.query(Video).filter(Video.id == video_id).first()
            if not video:
                return []
            return db.query(Video).filter(
                Video.id != video_id,
                Video.category_id == video.category_id
            ).order_by(desc(Video.play_count)).limit(limit).all()
    
    @staticmethod
    def count_all_videos() -> int:
        with get_session() as db:
            return db.query(func.count(Video.id)).scalar()
    
    @staticmethod
    def get_total_play_count() -> int:
        with get_session() as db:
            result = db.query(func.sum(Video.play_count)).scalar()
            return result or 0

class EpisodeService:
    @staticmethod
    def create_episode(
        video_id: int, episode_number: int,
        video_url: str, title: str = None,
        duration: int = 0, thumbnail: str = None
    ) -> Episode:
        with get_session() as db:
            episode = Episode(
                video_id=video_id,
                episode_number=episode_number,
                video_url=video_url,
                title=title or f"第{episode_number}集",
                duration=duration,
                thumbnail=thumbnail
            )
            db.add(episode)
            db.commit()
            db.refresh(episode)
            return episode
    
    @staticmethod
    def get_episodes_by_video(video_id: int) -> List[Episode]:
        with get_session() as db:
            return db.query(Episode).filter(Episode.video_id == video_id).order_by(Episode.episode_number).all()
    
    @staticmethod
    def get_episode_by_id(episode_id: int) -> Optional[Episode]:
        with get_session() as db:
            return db.query(Episode).filter(Episode.id == episode_id).first()
    
    @staticmethod
    def get_episode_by_number(video_id: int, episode_number: int) -> Optional[Episode]:
        with get_session() as db:
            return db.query(Episode).filter(
                Episode.video_id == video_id,
                Episode.episode_number == episode_number
            ).first()
    
    @staticmethod
    def delete_episode(episode_id: int) -> bool:
        with get_session() as db:
            episode = db.query(Episode).filter(Episode.id == episode_id).first()
            if episode:
                db.delete(episode)
                db.commit()
                return True
            return False

class WatchHistoryService:
    @staticmethod
    def add_or_update_history(
        user_id: int, video_id: int,
        progress: float, episode_id: int = None
    ) -> WatchHistory:
        with get_session() as db:
            existing = db.query(WatchHistory).filter(
                WatchHistory.user_id == user_id,
                WatchHistory.video_id == video_id,
                WatchHistory.episode_id == episode_id
            ).first()
            
            if existing:
                existing.progress = progress
                existing.watched_at = datetime.utcnow()
            else:
                history = WatchHistory(
                    user_id=user_id,
                    video_id=video_id,
                    episode_id=episode_id,
                    progress=progress
                )
                db.add(history)
            
            db.commit()
            return existing or db.query(WatchHistory).filter(
                WatchHistory.user_id == user_id,
                WatchHistory.video_id == video_id,
                WatchHistory.episode_id == episode_id
            ).first()
    
    @staticmethod
    def get_user_history(user_id: int, limit: int = 50) -> List[WatchHistory]:
        with get_session() as db:
            return db.query(WatchHistory).filter(
                WatchHistory.user_id == user_id
            ).order_by(desc(WatchHistory.watched_at)).limit(limit).all()
    
    @staticmethod
    def get_watch_progress(user_id: int, video_id: int, episode_id: int = None) -> float:
        with get_session() as db:
            history = db.query(WatchHistory).filter(
                WatchHistory.user_id == user_id,
                WatchHistory.video_id == video_id,
                WatchHistory.episode_id == episode_id
            ).first()
            return history.progress if history else 0.0
    
    @staticmethod
    def clear_user_history(user_id: int):
        with get_session() as db:
            db.query(WatchHistory).filter(WatchHistory.user_id == user_id).delete()
            db.commit()

class FavoriteService:
    @staticmethod
    def add_favorite(user_id: int, video_id: int) -> Favorite:
        with get_session() as db:
            existing = db.query(Favorite).filter(
                Favorite.user_id == user_id,
                Favorite.video_id == video_id
            ).first()
            
            if existing:
                return existing
            
            favorite = Favorite(user_id=user_id, video_id=video_id)
            db.add(favorite)
            db.commit()
            db.refresh(favorite)
            return favorite
    
    @staticmethod
    def remove_favorite(user_id: int, video_id: int) -> bool:
        with get_session() as db:
            favorite = db.query(Favorite).filter(
                Favorite.user_id == user_id,
                Favorite.video_id == video_id
            ).first()
            
            if favorite:
                db.delete(favorite)
                db.commit()
                return True
            return False
    
    @staticmethod
    def is_favorite(user_id: int, video_id: int) -> bool:
        with get_session() as db:
            return db.query(Favorite).filter(
                Favorite.user_id == user_id,
                Favorite.video_id == video_id
            ).first() is not None
    
    @staticmethod
    def get_user_favorites(user_id: int, limit: int = 100) -> List[Favorite]:
        with get_session() as db:
            return db.query(Favorite).filter(
                Favorite.user_id == user_id
            ).order_by(desc(Favorite.created_at)).limit(limit).all()
    
    @staticmethod
    def count_user_favorites(user_id: int) -> int:
        with get_session() as db:
            return db.query(func.count(Favorite.id)).filter(Favorite.user_id == user_id).scalar()

class CommentService:
    @staticmethod
    def create_comment(
        user_id: int, video_id: int,
        content: str, rating: float = 0.0
    ) -> Comment:
        with get_session() as db:
            comment = Comment(
                user_id=user_id,
                video_id=video_id,
                content=content,
                rating=rating
            )
            db.add(comment)
            db.commit()
            db.refresh(comment)
            
            if rating > 0:
                video = db.query(Video).filter(Video.id == video_id).first()
                if video:
                    total_rating = video.rating * video.rating_count + rating
                    video.rating_count += 1
                    video.rating = total_rating / video.rating_count
                    db.commit()
            
            return comment
    
    @staticmethod
    def get_comments_by_video(video_id: int, skip: int = 0, limit: int = 20) -> List[Comment]:
        with get_session() as db:
            return db.query(Comment).filter(
                Comment.video_id == video_id,
                Comment.is_approved == True
            ).order_by(desc(Comment.created_at)).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_comment_by_id(comment_id: int) -> Optional[Comment]:
        with get_session() as db:
            return db.query(Comment).filter(Comment.id == comment_id).first()
    
    @staticmethod
    def delete_comment(comment_id: int) -> bool:
        with get_session() as db:
            comment = db.query(Comment).filter(Comment.id == comment_id).first()
            if comment:
                db.delete(comment)
                db.commit()
                return True
            return False
    
    @staticmethod
    def count_comments_by_video(video_id: int) -> int:
        with get_session() as db:
            return db.query(func.count(Comment.id)).filter(
                Comment.video_id == video_id,
                Comment.is_approved == True
            ).scalar()
