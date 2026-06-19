from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Genre(models.Model):
    name = models.CharField("Жанр", max_length=60, unique=True)
    slug = models.SlugField("Слаг", unique=True)
    description = models.TextField("Описание", blank=True)

    class Meta:
        verbose_name = "Жанр"
        verbose_name_plural = "Жанры"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Artist(models.Model):
    external_id = models.PositiveIntegerField(
        "ID в SoundCloud", unique=True, null=True, blank=True
    )
    name = models.CharField("Исполнитель", max_length=120)
    slug = models.SlugField("Слаг", unique=True)
    genre = models.ForeignKey(
        Genre, on_delete=models.CASCADE, related_name="artists", verbose_name="Жанр"
    )
    country = models.CharField("Страна", max_length=60, blank=True)
    followers_count = models.PositiveIntegerField("Подписчиков", default=0)
    bio = models.TextField("Описание", blank=True)
    avatar_url = models.URLField("Аватар", blank=True)
    subscribers = models.ManyToManyField(
        User,
        through="Subscription",
        related_name="followed_artists",
        verbose_name="Отслеживают",
    )

    class Meta:
        verbose_name = "Исполнитель"
        verbose_name_plural = "Исполнители"
        ordering = ["-followers_count", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("music:artist_detail", args=[self.slug])

    @property
    def total_plays(self):
        return sum(release.plays_count for release in self.releases.all())

    @property
    def engagement_rate(self):
        plays = 0
        reactions = 0
        for release in self.releases.all():
            plays += release.plays_count
            reactions += release.likes_count + release.reposts_count
        if plays == 0:
            return 0.0
        return round(reactions / plays * 100, 2)


class Release(models.Model):
    external_id = models.PositiveIntegerField(
        "ID в SoundCloud", unique=True, null=True, blank=True
    )
    title = models.CharField("Название релиза", max_length=200)
    artist = models.ForeignKey(
        Artist, on_delete=models.CASCADE, related_name="releases", verbose_name="Исполнитель"
    )
    genre = models.ForeignKey(
        Genre, on_delete=models.CASCADE, related_name="releases", verbose_name="Жанр"
    )
    release_date = models.DateField("Дата релиза")
    duration_seconds = models.PositiveIntegerField("Длительность, сек", default=0)
    plays_count = models.PositiveIntegerField("Прослушиваний", default=0)
    likes_count = models.PositiveIntegerField("Лайков", default=0)
    reposts_count = models.PositiveIntegerField("Репостов", default=0)
    artwork_url = models.URLField("Обложка", blank=True)

    class Meta:
        verbose_name = "Релиз"
        verbose_name_plural = "Релизы"
        ordering = ["-release_date"]

    def __str__(self):
        return f"{self.artist.name} — {self.title}"

    def get_absolute_url(self):
        return reverse("music:release_detail", args=[self.pk])

    @property
    def engagement_rate(self):
        if self.plays_count == 0:
            return 0.0
        return round((self.likes_count + self.reposts_count) / self.plays_count * 100, 2)


class PopularitySnapshot(models.Model):
    artist = models.ForeignKey(
        Artist, on_delete=models.CASCADE, related_name="snapshots", verbose_name="Исполнитель"
    )
    captured_date = models.DateField("Дата замера")
    followers_count = models.PositiveIntegerField("Подписчиков")
    total_plays = models.PositiveIntegerField("Всего прослушиваний")

    class Meta:
        verbose_name = "Замер популярности"
        verbose_name_plural = "Замеры популярности"
        ordering = ["captured_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["artist", "captured_date"], name="unique_snapshot_per_day"
            )
        ]

    def __str__(self):
        return f"{self.artist.name} @ {self.captured_date}"


class Subscription(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="subscriptions", verbose_name="Пользователь"
    )
    artist = models.ForeignKey(
        Artist, on_delete=models.CASCADE, verbose_name="Исполнитель"
    )
    created_at = models.DateTimeField("Добавлено", auto_now_add=True)

    class Meta:
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "artist"], name="unique_subscription"
            )
        ]

    def __str__(self):
        return f"{self.user.username} → {self.artist.name}"


class ReleaseReview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор")
    release = models.ForeignKey(
        Release, on_delete=models.CASCADE, related_name="reviews", verbose_name="Релиз"
    )
    rating = models.PositiveSmallIntegerField(
        "Оценка", validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField("Отзыв")
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "release"], name="unique_review_per_user_release"
            )
        ]

    def __str__(self):
        return f"{self.user.username} → {self.release.title}: {self.rating}/5"
