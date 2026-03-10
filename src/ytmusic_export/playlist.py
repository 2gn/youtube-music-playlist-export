"""Fetch and represent YouTube Music playlist data."""

from dataclasses import dataclass

from ytmusicapi import YTMusic


class PrivatePlaylistError(Exception):
    """Raised when a playlist is private or otherwise inaccessible without authentication."""


@dataclass
class Track:
    video_id: str
    title: str
    artists: list[str]
    duration_seconds: int | None

    @property
    def url(self) -> str:
        return f"https://music.youtube.com/watch?v={self.video_id}"

    @property
    def artist_str(self) -> str:
        return ", ".join(self.artists)


@dataclass
class Playlist:
    id: str
    title: str
    tracks: list[Track]


def fetch_playlist(client: YTMusic, playlist_id: str) -> Playlist:
    """Fetch all tracks from a YouTube Music playlist.

    Handles pagination automatically via ytmusicapi's ``limit=None``.

    Raises:
        PrivatePlaylistError: If the playlist is private or requires authentication.
    """
    try:
        raw = client.get_playlist(playlist_id, limit=None)
    except KeyError as exc:
        raise PrivatePlaylistError(
            f"Playlist {playlist_id!r} is private or inaccessible. "
            "Authenticate with 'ytmusic-export auth' and retry."
        ) from exc
    title: str = raw.get("title", playlist_id)
    tracks: list[Track] = []

    for item in raw.get("tracks") or []:
        video_id = item.get("videoId")
        if not video_id:
            continue

        artists = [a["name"] for a in (item.get("artists") or []) if a.get("name")]
        duration_seconds = _parse_duration(item.get("duration"))

        tracks.append(
            Track(
                video_id=video_id,
                title=item.get("title") or "Unknown",
                artists=artists,
                duration_seconds=duration_seconds,
            )
        )

    return Playlist(id=playlist_id, title=title, tracks=tracks)


def _parse_duration(value: str | None) -> int | None:
    """Convert a ``"mm:ss"`` or ``"h:mm:ss"`` string to total seconds."""
    if not value:
        return None
    parts = value.split(":")
    try:
        seconds = 0
        for part in parts:
            seconds = seconds * 60 + int(part)
        return seconds
    except ValueError:
        return None
