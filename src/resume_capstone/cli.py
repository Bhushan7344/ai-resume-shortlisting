"""CLI entrypoint; ingest and ask wired in subsequent commits."""

import typer

app = typer.Typer(no_args_is_help=True, help="Resume shortlisting agentic assistant.")


@app.command()
def version() -> None:
    """Print package version stub (scaffold)."""
    from resume_capstone import __version__

    typer.echo(__version__)


def run() -> None:
    app()


if __name__ == "__main__":
    run()
