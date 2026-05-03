from datetime import datetime
from database import (
    initialize_database,
    UserService, CategoryService, VideoService, EpisodeService
)
from utils import hash_password

def create_sample_categories():
    categories = [
        {'name': '电影', 'icon': '🎬', 'sort_order': 1},
        {'name': '电视剧', 'icon': '📺', 'sort_order': 2},
        {'name': '综艺', 'icon': '🎤', 'sort_order': 3},
        {'name': '动漫', 'icon': '🎨', 'sort_order': 4},
        {'name': '纪录片', 'icon': '📽️', 'sort_order': 5},
        {'name': '音乐', 'icon': '🎵', 'sort_order': 6},
    ]
    
    for cat in categories:
        existing = CategoryService.get_category_by_name(cat['name'])
        if not existing:
            CategoryService.create_category(
                name=cat['name'],
                icon=cat['icon'],
                sort_order=cat['sort_order']
            )
            print(f"创建分类: {cat['name']}")
        else:
            print(f"分类已存在: {cat['name']}")

def create_admin_user():
    admin = UserService.get_user_by_username('admin')
    if not admin:
        UserService.create_user(
            username='admin',
            email='admin@example.com',
            password_hash=hash_password('admin123'),
            nickname='管理员'
        )
        print("创建管理员用户: admin / admin123")
    else:
        print("管理员用户已存在")

def create_sample_user():
    user = UserService.get_user_by_username('demo')
    if not user:
        UserService.create_user(
            username='demo',
            email='demo@example.com',
            password_hash=hash_password('demo123'),
            nickname='演示用户'
        )
        print("创建演示用户: demo / demo123")
    else:
        print("演示用户已存在")

def create_sample_videos():
    categories = CategoryService.get_all_categories()
    category_map = {cat.name: cat.id for cat in categories}
    
    sample_movies = [
        {
            'title': '星际穿越',
            'description': '在不久的未来，地球环境急剧恶化，人类面临灭绝的危机。一队宇航员穿越虫洞，寻找人类新家园的故事。',
            'category': '电影',
            'duration': 169 * 60,
            'director': '克里斯托弗·诺兰',
            'actors': '马修·麦康纳, 安妮·海瑟薇, 杰西卡·查斯坦',
            'tags': '科幻,冒险,剧情',
            'release_year': 2014,
            'is_featured': True,
            'rating': 9.3
        },
        {
            'title': '盗梦空间',
            'description': '道姆·柯布是一位经验丰富的窃贼，他专门从别人的潜意识中盗取有价值的秘密。',
            'category': '电影',
            'duration': 148 * 60,
            'director': '克里斯托弗·诺兰',
            'actors': '莱昂纳多·迪卡普里奥, 约瑟夫·高登-莱维特, 艾伦·佩吉',
            'tags': '科幻,悬疑,动作',
            'release_year': 2010,
            'is_featured': True,
            'rating': 9.2
        },
        {
            'title': '肖申克的救赎',
            'description': '银行家安迪被冤枉杀害妻子及其情人，被判终身监禁。在肖申克监狱中，他与瑞德建立了深厚的友谊。',
            'category': '电影',
            'duration': 142 * 60,
            'director': '弗兰克·德拉邦特',
            'actors': '蒂姆·罗宾斯, 摩根·弗里曼',
            'tags': '剧情,犯罪',
            'release_year': 1994,
            'is_featured': True,
            'rating': 9.7
        },
        {
            'title': '阿甘正传',
            'description': '阿甘是一个智商只有75的低能儿，但他的人生却不平凡。他参与了美国历史上的多个重要事件。',
            'category': '电影',
            'duration': 142 * 60,
            'director': '罗伯特·泽米吉斯',
            'actors': '汤姆·汉克斯, 罗宾·怀特',
            'tags': '剧情,爱情',
            'release_year': 1994,
            'is_featured': False,
            'rating': 9.5
        }
    ]
    
    sample_series = [
        {
            'title': '狂飙',
            'description': '以扫黑除恶常态化和政法队伍教育整顿为背景，讲述了以刑警安欣为代表的政法队伍与以高启强为首的黑恶势力长达二十年的正邪较量。',
            'category': '电视剧',
            'duration': 45 * 60,
            'director': '徐纪周',
            'actors': '张译, 张颂文, 李一桐',
            'tags': '犯罪,剧情',
            'release_year': 2023,
            'is_featured': True,
            'is_series': True,
            'total_episodes': 39,
            'rating': 8.5
        },
        {
            'title': '三体',
            'description': '根据刘慈欣同名科幻小说改编，讲述了地球文明与三体文明的首次接触，以及由此引发的一系列危机。',
            'category': '电视剧',
            'duration': 45 * 60,
            'director': '杨磊',
            'actors': '张鲁一, 于和伟, 陈瑾',
            'tags': '科幻,剧情',
            'release_year': 2023,
            'is_featured': True,
            'is_series': True,
            'total_episodes': 30,
            'rating': 8.7
        }
    ]
    
    sample_anime = [
        {
            'title': '进击的巨人',
            'description': '人类为了躲避巨人的攻击，生活在三道高墙之后。艾伦·耶格尔立志要消灭所有巨人。',
            'category': '动漫',
            'duration': 24 * 60,
            'director': '荒木哲郎',
            'actors': '梶裕贵, 石川由依, 井上麻里奈',
            'tags': '动作,奇幻,热血',
            'release_year': 2013,
            'is_featured': True,
            'is_series': True,
            'total_episodes': 87,
            'rating': 9.1
        },
        {
            'title': '鬼灭之刃',
            'description': '炭治郎为了拯救被鬼杀害的家人和变成鬼的妹妹祢豆子，踏上了成为鬼杀队剑士的道路。',
            'category': '动漫',
            'duration': 24 * 60,
            'director': '外崎春雄',
            'actors': '花江夏树, 鬼头明里, 下野纮',
            'tags': '动作,奇幻,热血',
            'release_year': 2019,
            'is_featured': True,
            'is_series': True,
            'total_episodes': 44,
            'rating': 8.8
        }
    ]
    
    sample_documentaries = [
        {
            'title': '地球脉动',
            'description': '一部震撼人心的自然纪录片，展示了地球上最壮观的自然景观和野生动物的生活。',
            'category': '纪录片',
            'duration': 50 * 60,
            'director': '大卫·爱登堡',
            'actors': '大卫·爱登堡',
            'tags': '自然,纪录片',
            'release_year': 2006,
            'is_featured': False,
            'rating': 9.7
        }
    ]
    
    all_samples = sample_movies + sample_series + sample_anime + sample_documentaries
    
    for sample in all_samples:
        existing = VideoService.search_videos(sample['title'])
        if not existing:
            category_id = category_map.get(sample['category'])
            if category_id:
                video = VideoService.create_video(
                    title=sample['title'],
                    description=sample['description'],
                    category_id=category_id,
                    video_url=f"/static/videos/{sample['title']}.mp4",
                    thumbnail=f"/static/thumbnails/{sample['title']}.jpg",
                    duration=sample['duration'],
                    director=sample['director'],
                    actors=sample['actors'],
                    tags=sample['tags'],
                    release_year=sample['release_year'],
                    is_featured=sample.get('is_featured', False),
                    is_series=sample.get('is_series', False),
                    total_episodes=sample.get('total_episodes', 1)
                )
                VideoService.update_video(video.id, rating=sample['rating'], rating_count=100, play_count=10000)
                print(f"创建视频: {sample['title']}")
                
                if sample.get('is_series'):
                    for i in range(1, min(sample['total_episodes'], 5) + 1):
                        EpisodeService.create_episode(
                            video_id=video.id,
                            episode_number=i,
                            video_url=f"/static/videos/{sample['title']}_ep{i}.mp4",
                            title=f"第{i}集",
                            duration=2400 if sample['category'] == '动漫' else 2700
                        )
                    print(f"  创建了 {min(sample['total_episodes'], 5)} 集示例剧集")
        else:
            print(f"视频已存在: {sample['title']}")

def init_all():
    print("=" * 50)
    print("初始化数据库和示例数据")
    print("=" * 50)
    
    print("\n[1] 初始化数据库...")
    initialize_database()
    print("数据库初始化完成")
    
    print("\n[2] 创建分类...")
    create_sample_categories()
    
    print("\n[3] 创建管理员用户...")
    create_admin_user()
    
    print("\n[4] 创建演示用户...")
    create_sample_user()
    
    print("\n[5] 创建示例视频...")
    create_sample_videos()
    
    print("\n" + "=" * 50)
    print("初始化完成！")
    print("=" * 50)
    print("\n可用账号:")
    print("  管理员: admin / admin123")
    print("  普通用户: demo / demo123")

if __name__ == '__main__':
    init_all()
