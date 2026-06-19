from django.contrib import admin

from .models import (
    Artist,
    Genre,
    PopularitySnapshot,
    Release,
    ReleaseReview,
    Subscription,
)


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


class SnapshotInline(admin.TabularInline):
    model = PopularitySnapshot
    extra = 0


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ("name", "genre", "country", "followers_count")
    list_filter = ("genre", "country")
    search_fields = ("name", "country")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SnapshotInline]


@admin.register(Release)
class ReleaseAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "genre", "release_date", "plays_count", "likes_count")
    list_filter = ("genre", "release_date")
    search_fields = ("title", "artist__name")
    list_select_related = ("artist", "genre")


@admin.register(PopularitySnapshot)
class PopularitySnapshotAdmin(admin.ModelAdmin):
    list_display = ("artist", "captured_date", "followers_count", "total_plays")
    list_filter = ("captured_date",)
    search_fields = ("artist__name",)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "artist", "created_at")
    search_fields = ("user__username", "artist__name")


@admin.register(ReleaseReview)
class ReleaseReviewAdmin(admin.ModelAdmin):
    list_display = ("release", "user", "rating", "created_at")
    list_filter = ("rating",)
    search_fields = ("release__title", "user__username")
