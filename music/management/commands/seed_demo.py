import datetime
import random

from django.core.management.base import BaseCommand

from music.models import Artist, Genre, PopularitySnapshot, Release

GENRES = [
    ("House", "house", "Танцевальная электроника с ритмом 4/4."),
    ("Techno", "techno", "Жёсткая ритмичная электроника."),
    ("Hip-Hop", "hip-hop", "Хип-хоп и рэп-релизы."),
    ("Lo-Fi", "lo-fi", "Расслабленные биты для учёбы и отдыха."),
    ("Drum & Bass", "dnb", "Быстрые брейкбиты и глубокий бас."),
    ("Ambient", "ambient", "Атмосферная фоновая электроника."),
]

ARTISTS = [
    ("Nova Pulse", "house", "Россия", 48200),
    ("Midnight Carla", "house", "Германия", 31500),
    ("Deep Sector", "techno", "Нидерланды", 64800),
    ("Grid Walker", "techno", "Россия", 22700),
    ("MC Verbatim", "hip-hop", "США", 95300),
    ("Slow Tape", "lo-fi", "Япония", 41200),
    ("Dusty Loops", "lo-fi", "Россия", 18900),
    ("Breaker Unit", "dnb", "Великобритания", 53400),
    ("Echo Field", "ambient", "Исландия", 27600),
    ("Violet Haze", "ambient", "Россия", 15300),
]

RELEASE_TITLES = [
    "First Light", "Night Drive", "Afterglow", "Lost Signal", "Paper Moon",
    "Velvet Static", "Concrete Dreams", "Slow Burn", "Neon Rain", "Inner Tide",
    "Glass Tower", "Far Shore", "Pulse Theory", "Hollow Sun", "City Fade",
]


class Command(BaseCommand):
    help = "Наполняет базу демонстрационными музыкальными данными."

    def handle(self, *args, **options):
        random.seed(42)

        genres = {}
        for name, slug, description in GENRES:
            genre, _ = Genre.objects.get_or_create(
                slug=slug, defaults={"name": name, "description": description}
            )
            genres[slug] = genre

        today = datetime.date.today()
        created_artists = 0
        created_releases = 0
        created_snapshots = 0

        for name, genre_slug, country, followers in ARTISTS:
            slug = name.lower().replace(" ", "-")
            artist, was_created = Artist.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "genre": genres[genre_slug],
                    "country": country,
                    "followers_count": followers,
                    "bio": f"{name} — исполнитель в жанре {genres[genre_slug].name}.",
                },
            )
            created_artists += int(was_created)

            for index in range(random.randint(2, 4)):
                title = random.choice(RELEASE_TITLES)
                plays = random.randint(8000, 320000)
                _, release_created = Release.objects.get_or_create(
                    artist=artist,
                    title=f"{title}",
                    defaults={
                        "genre": genres[genre_slug],
                        "release_date": today - datetime.timedelta(days=random.randint(20, 700)),
                        "duration_seconds": random.randint(120, 360),
                        "plays_count": plays,
                        "likes_count": int(plays * random.uniform(0.02, 0.09)),
                        "reposts_count": int(plays * random.uniform(0.005, 0.03)),
                    },
                )
                created_releases += int(release_created)

            base = int(followers * 0.7)
            total_plays_base = artist.total_plays
            for month in range(6):
                date = today - datetime.timedelta(days=(5 - month) * 30)
                growth = int(base * (1 + month * random.uniform(0.04, 0.09)))
                _, snap_created = PopularitySnapshot.objects.get_or_create(
                    artist=artist,
                    captured_date=date,
                    defaults={
                        "followers_count": growth,
                        "total_plays": int(total_plays_base * (0.6 + month * 0.08)),
                    },
                )
                created_snapshots += int(snap_created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Готово. Исполнителей: {created_artists}, релизов: {created_releases}, "
                f"замеров: {created_snapshots}. Всего исполнителей в базе: {Artist.objects.count()}."
            )
        )
