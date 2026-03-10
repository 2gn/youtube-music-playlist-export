"""Authentication helpers for ytmusicapi."""

from pathlib import Path

from ytmusicapi import YTMusic


DEFAULT_AUTH_FILE = Path.home() / ".config" / "ytmusic-export" / "oauth.json"


def get_client(auth_file: Path | None = None) -> YTMusic:
    """Return an authenticated YTMusic client.

    Falls back to unauthenticated access when no auth file is found,
    which only works for public playlists.
    """
    resolved = auth_file or DEFAULT_AUTH_FILE
    if resolved.exists():
        return YTMusic(str(resolved))
    return YTMusic()


def setup_oauth(auth_file: Path | None = None) -> Path:
    """Run the interactive OAuth setup and write credentials to *auth_file*.

    Returns the path where credentials were saved.
    """
    resolved = auth_file or DEFAULT_AUTH_FILE
    resolved.parent.mkdir(parents=True, exist_ok=True)
    YTMusic.setup_oauth(filepath=str(resolved), open_browser=True)
    return resolved
