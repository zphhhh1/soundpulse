from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import analytics
from .discovery import discover_artists
from .forms import DiscoveryForm, ReleaseReviewForm, SignUpForm
from .models import Artist, Genre, Release, Subscription


def index(request):
    rising = (
        Artist.objects.annotate(release_count=Count("releases"))
        .order_by("-followers_count")[:6]
    )
    context = {
        "total_artists": Artist.objects.count(),
        "total_releases": Release.objects.count(),
        "total_genres": Genre.objects.count(),
        "top_genres": (
            Genre.objects.annotate(num=Count("artists")).order_by("-num")[:5]
        ),
        "rising_artists": rising,
    }
    return render(request, "music/index.html", context)


def artist_list(request):
    artists = Artist.objects.select_related("genre").annotate(
        release_count=Count("releases")
    )

    selected_genre = request.GET.get("genre", "")
    search = request.GET.get("q", "").strip()
    ordering = request.GET.get("order", "-followers_count")

    if selected_genre:
        artists = artists.filter(genre__slug=selected_genre)
    if search:
        artists = artists.filter(
            Q(name__icontains=search) | Q(country__icontains=search)
        )

    allowed_orders = {"-followers_count", "followers_count", "name", "-release_count"}
    if ordering in allowed_orders:
        artists = artists.order_by(ordering)

    context = {
        "artists": artists,
        "genres": Genre.objects.all(),
        "selected_genre": selected_genre,
        "search": search,
        "ordering": ordering,
    }
    return render(request, "music/artist_list.html", context)


def artist_detail(request, slug):
    artist = get_object_or_404(
        Artist.objects.select_related("genre"), slug=slug
    )
    releases = artist.releases.select_related("genre")
    is_subscribed = (
        request.user.is_authenticated
        and Subscription.objects.filter(user=request.user, artist=artist).exists()
    )
    context = {
        "artist": artist,
        "releases": releases,
        "is_subscribed": is_subscribed,
        "chart": analytics.artist_popularity_chart(artist),
    }
    return render(request, "music/artist_detail.html", context)


def release_list(request):
    releases = Release.objects.select_related("artist", "genre")

    selected_genre = request.GET.get("genre", "")
    search = request.GET.get("q", "").strip()
    ordering = request.GET.get("order", "-release_date")

    if selected_genre:
        releases = releases.filter(genre__slug=selected_genre)
    if search:
        releases = releases.filter(
            Q(title__icontains=search) | Q(artist__name__icontains=search)
        )

    allowed_orders = {"-release_date", "release_date", "-plays_count", "-likes_count"}
    if ordering in allowed_orders:
        releases = releases.order_by(ordering)

    context = {
        "releases": releases,
        "genres": Genre.objects.all(),
        "selected_genre": selected_genre,
        "search": search,
        "ordering": ordering,
    }
    return render(request, "music/release_list.html", context)


def release_detail(request, pk):
    release = get_object_or_404(
        Release.objects.select_related("artist", "genre"), pk=pk
    )
    reviews = release.reviews.select_related("user")
    avg_rating = reviews.aggregate(value=Avg("rating"))["value"]

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.warning(request, "Войдите, чтобы оставить отзыв.")
            return redirect("login")
        form = ReleaseReviewForm(request.POST)
        if form.is_valid():
            if release.reviews.filter(user=request.user).exists():
                messages.error(request, "Вы уже оставляли отзыв на этот релиз.")
            else:
                review = form.save(commit=False)
                review.release = release
                review.user = request.user
                review.save()
                messages.success(request, "Отзыв добавлен.")
            return redirect("music:release_detail", pk=release.pk)
    else:
        form = ReleaseReviewForm()

    context = {
        "release": release,
        "reviews": reviews,
        "avg_rating": avg_rating,
        "form": form,
    }
    return render(request, "music/release_detail.html", context)


def analytics_dashboard(request):
    context = {
        "genre_summary": analytics.genre_summary(),
        "top_artists": analytics.top_artists(),
        "plays_chart": analytics.plays_by_genre_chart(),
        "engagement_chart": analytics.engagement_chart(),
    }
    return render(request, "music/analytics.html", context)


def discovery(request):
    scored = []
    if request.method == "POST":
        form = DiscoveryForm(request.POST)
        if form.is_valid():
            genre = form.cleaned_data["genre"]
            priority = form.cleaned_data["priority"]
            limit = form.cleaned_data["limit"]
            scored = discover_artists(genre, priority, limit)
            if not scored:
                messages.info(request, "В этом жанре пока нет исполнителей.")
    else:
        form = DiscoveryForm()
    return render(request, "music/discovery.html", {"form": form, "scored": scored})


@login_required
@require_POST
def toggle_subscription(request, slug):
    artist = get_object_or_404(Artist, slug=slug)
    subscription = Subscription.objects.filter(user=request.user, artist=artist)
    if subscription.exists():
        subscription.delete()
        messages.info(request, f"Вы отписались от {artist.name}.")
    else:
        Subscription.objects.create(user=request.user, artist=artist)
        messages.success(request, f"Вы отслеживаете {artist.name}.")
    return redirect("music:artist_detail", slug=slug)


@login_required
def my_artists(request):
    subscriptions = (
        Subscription.objects.filter(user=request.user)
        .select_related("artist__genre")
        .prefetch_related("artist__releases")
    )
    return render(request, "music/my_artists.html", {"subscriptions": subscriptions})


def register(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно.")
            return redirect("music:index")
    else:
        form = SignUpForm()
    return render(request, "registration/register.html", {"form": form})
