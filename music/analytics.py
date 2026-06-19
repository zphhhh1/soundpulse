import base64
import io

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from .models import PopularitySnapshot, Release


def _releases_dataframe():
    rows = Release.objects.select_related("artist", "genre").values(
        "title",
        "plays_count",
        "likes_count",
        "reposts_count",
        "release_date",
        "artist__name",
        "genre__name",
    )
    frame = pd.DataFrame(list(rows))
    if not frame.empty:
        frame = frame.rename(
            columns={"artist__name": "artist", "genre__name": "genre"}
        )
        frame["engagement"] = (
            (frame["likes_count"] + frame["reposts_count"])
            / frame["plays_count"].replace(0, pd.NA)
            * 100
        ).round(2)
    return frame


def genre_summary():
    frame = _releases_dataframe()
    if frame.empty:
        return []

    grouped = (
        frame.groupby("genre")
        .agg(
            releases=("title", "count"),
            total_plays=("plays_count", "sum"),
            avg_plays=("plays_count", "mean"),
            avg_engagement=("engagement", "mean"),
        )
        .round(1)
        .reset_index()
        .sort_values("total_plays", ascending=False)
    )
    return grouped.to_dict("records")


def top_artists(limit=10):
    frame = _releases_dataframe()
    if frame.empty:
        return []

    grouped = (
        frame.groupby("artist")
        .agg(
            releases=("title", "count"),
            total_plays=("plays_count", "sum"),
            avg_engagement=("engagement", "mean"),
        )
        .round(1)
        .reset_index()
        .sort_values("total_plays", ascending=False)
        .head(limit)
    )
    return grouped.to_dict("records")


def _figure_to_base64(fig):
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight", dpi=110)
    plt.close(fig)
    buffer.seek(0)
    encoded = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"


def plays_by_genre_chart():
    frame = _releases_dataframe()
    if frame.empty:
        return ""

    pivot = frame.groupby("genre")["plays_count"].sum().sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(pivot.index, pivot.values, color="#ff5500")
    ax.set_xlabel("Суммарные прослушивания")
    ax.set_title("Прослушивания по жанрам")
    ax.grid(axis="x", alpha=0.3)
    return _figure_to_base64(fig)


def artist_popularity_chart(artist):
    snapshots = list(artist.snapshots.all())
    if len(snapshots) < 2:
        return ""

    dates = [snapshot.captured_date for snapshot in snapshots]
    followers = [snapshot.followers_count for snapshot in snapshots]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(dates, followers, marker="o", color="#ff5500", linewidth=2)
    ax.fill_between(dates, followers, alpha=0.1, color="#ff5500")
    ax.set_ylabel("Подписчики")
    ax.set_title(f"Динамика популярности: {artist.name}")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m.%y"))
    ax.grid(alpha=0.3)
    fig.autofmt_xdate()
    return _figure_to_base64(fig)


def engagement_chart():
    frame = _releases_dataframe()
    if frame.empty:
        return ""

    grouped = (
        frame.groupby("artist")["engagement"].mean().sort_values(ascending=False).head(8)
    )

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(grouped.index, grouped.values, color="#333333")
    ax.set_ylabel("Вовлечённость, %")
    ax.set_title("Средняя вовлечённость (лайки+репосты / прослушивания)")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.3)
    return _figure_to_base64(fig)
