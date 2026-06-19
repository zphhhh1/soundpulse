from dataclasses import dataclass

from .models import Artist


@dataclass
class ScoredArtist:
    artist: Artist
    score: float


def _normalize(value, minimum, maximum):
    if maximum == minimum:
        return 0.5
    return (value - minimum) / (maximum - minimum)


def _growth(artist):
    snapshots = list(artist.snapshots.all())
    if len(snapshots) < 2:
        return 0
    return max(0, snapshots[-1].followers_count - snapshots[0].followers_count)


PRIORITY_WEIGHTS = {
    "popular": {"followers": 1.5, "plays": 1.2, "engagement": 0.4, "growth": 0.4},
    "engaged": {"followers": 0.4, "plays": 0.6, "engagement": 1.8, "growth": 0.6},
    "rising": {"followers": 0.4, "plays": 0.6, "engagement": 0.6, "growth": 1.8},
}


def discover_artists(genre, priority, limit=5):
    artists = list(
        Artist.objects.filter(genre=genre).prefetch_related("releases", "snapshots")
    )
    if not artists:
        return []

    metrics = {
        artist.id: {
            "followers": artist.followers_count,
            "plays": artist.total_plays,
            "engagement": artist.engagement_rate,
            "growth": _growth(artist),
        }
        for artist in artists
    }

    bounds = {}
    for key in ("followers", "plays", "engagement", "growth"):
        values = [m[key] for m in metrics.values()]
        bounds[key] = (min(values), max(values))

    weights = PRIORITY_WEIGHTS.get(priority, PRIORITY_WEIGHTS["popular"])
    total_weight = sum(weights.values())

    results = []
    for artist in artists:
        m = metrics[artist.id]
        weighted = sum(
            _normalize(m[key], *bounds[key]) * weights[key] for key in weights
        )
        score = round(weighted / total_weight * 100, 1) if total_weight else 0.0
        results.append(ScoredArtist(artist=artist, score=score))

    results.sort(key=lambda item: item.score, reverse=True)
    return results[:limit]
