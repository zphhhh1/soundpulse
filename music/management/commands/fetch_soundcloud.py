import datetime

import requests
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from music.models import Artist, Genre, PopularitySnapshot, Release

API_BASE = "https://api.soundcloud.com"


class Command(BaseCommand):
    help = "Загружает релизы исполнителя из SoundCloud API по поисковому запросу."

    def add_arguments(self, parser):
        parser.add_argument("query", type=str, help="Поисковый запрос (жанр или имя)")
        parser.add_argument("--genre", type=str, default="house")
        parser.add_argument("--limit", type=int, default=20)

    def handle(self, *args, **options):
        client_id = settings.SOUNDCLOUD_CLIENT_ID
        if not client_id:
            self.stderr.write(
                self.style.ERROR(
                    "Не задан SOUNDCLOUD_CLIENT_ID. Укажите client_id в файле .env."
                )
            )
            return

        genre, _ = Genre.objects.get_or_create(
            slug=slugify(options["genre"]),
            defaults={"name": options["genre"].title()},
        )

        url = f"{API_BASE}/tracks"
        params = {
            "client_id": client_id,
            "q": options["query"],
            "limit": options["limit"],
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
        except requests.RequestException as error:
            self.stderr.write(self.style.ERROR(f"Ошибка запроса к API: {error}"))
            return

        tracks = response.json()
        imported = 0
        today = datetime.date.today()

        for track in tracks:
            user = track.get("user") or {}
            artist_name = user.get("username")
            if not artist_name:
                continue

            artist, _ = Artist.objects.get_or_create(
                slug=slugify(artist_name) or f"artist-{user.get('id')}",
                defaults={
                    "name": artist_name,
                    "genre": genre,
                    "external_id": user.get("id"),
                    "country": user.get("country", ""),
                    "followers_count": user.get("followers_count") or 0,
                    "avatar_url": user.get("avatar_url", ""),
                },
            )

            Release.objects.update_or_create(
                external_id=track.get("id"),
                defaults={
                    "title": track.get("title", "—")[:200],
                    "artist": artist,
                    "genre": genre,
                    "release_date": today,
                    "duration_seconds": int((track.get("duration") or 0) / 1000),
                    "plays_count": track.get("playback_count") or 0,
                    "likes_count": track.get("favoritings_count") or 0,
                    "reposts_count": track.get("reposts_count") or 0,
                    "artwork_url": track.get("artwork_url", "") or "",
                },
            )

            PopularitySnapshot.objects.update_or_create(
                artist=artist,
                captured_date=today,
                defaults={
                    "followers_count": user.get("followers_count") or 0,
                    "total_plays": artist.total_plays,
                },
            )
            imported += 1

        self.stdout.write(
            self.style.SUCCESS(f"Импортировано релизов: {imported}.")
        )
