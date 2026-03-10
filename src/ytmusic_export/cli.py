"""CLI entry point for ytmusic-export."""

from pathlib import Path
from typing import Annotated, Optional

import typer

from ytmusic_export.auth import DEFAULT_AUTH_FILE, get_client, setup_oauth
from ytmusic_export.exporter import export_m3u
from ytmusic_export.playlist import PrivatePlaylistError, fetch_playlist

app = typer.Typer(
    name="ytmusic-export",
    help="Export YouTube Music playlists to M3U files.",
    no_args_is_help=True,
)


@app.command()
def export(
    playlist_id: Annotated[str, typer.Argument(help="YouTube Music playlist ID (e.g. PLxxxxx or 'LM' for liked songs)")],
    output: Annotated[Optional[Path], typer.Option("--output", "-o", help="Output .m3u file path. Defaults to <playlist_title>.m3u")] = None,
    auth_file: Annotated[Optional[Path], typer.Option("--auth", help="Path to OAuth credentials file")] = None,
) -> None:
    """Export a YouTube Music playlist to an M3U file."""
    client = get_client(auth_file)

    typer.echo(f"Fetching playlist {playlist_id!r}…")
    try:
        playlist = fetch_playlist(client, playlist_id)
    except PrivatePlaylistError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1)
    except Exception as exc:
        typer.echo(f"Error fetching playlist: {exc}", err=True)
        raise typer.Exit(1)

    dest = output or Path(f"{_safe_filename(playlist.title)}.m3u")

    count = export_m3u(playlist, dest)
    typer.echo(f"Exported {count} track(s) → {dest}")


@app.command()
def auth(
    auth_file: Annotated[Optional[Path], typer.Option("--file", "-f", help="Where to save OAuth credentials")] = None,
) -> None:
    """Authenticate with YouTube Music via OAuth (required for private playlists)."""
    typer.echo("Opening browser for YouTube Music OAuth…")
    try:
        saved = setup_oauth(auth_file)
    except Exception as exc:
        typer.echo(f"Authentication failed: {exc}", err=True)
        raise typer.Exit(1)
    typer.echo(f"Credentials saved to {saved}")
    typer.echo(f"Default location: {DEFAULT_AUTH_FILE}")


def _safe_filename(name: str) -> str:
    """Strip characters that are unsafe in file names."""
    return "".join(c if c.isalnum() or c in " _-" else "_" for c in name).strip() or "playlist"
