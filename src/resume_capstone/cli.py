from __future__ import annotations

import json
from pathlib import Path

import typer

from resume_capstone import __version__
from resume_capstone.config import get_settings
from resume_capstone.graph.graph import run_agent_turn
from resume_capstone.rag.chunking import ChunkStrategy
from resume_capstone.rag.pipeline import ingest_default_data_folder
from resume_capstone.tools.ats_db import ensure_ats_seeded

app = typer.Typer(no_args_is_help=True, help="Resume shortlisting agentic assistant.")


@app.command()
def version() -> None:
    """Print package version."""
    typer.echo(__version__)


@app.command("seed-ats")
def seed_ats(
    force: bool = typer.Option(
        False,
        "--force",
        help="Rebuild SQLite ATS from packaged seed.sql",
    ),
) -> None:
    """Initialize the SQLite ATS stub used by tooling."""
    settings = get_settings()
    db_path = settings.ats_db_path
    root = Path(__file__).resolve().parents[3]
    seed_path = root / "data/ats/seed.sql"
    from resume_capstone.tools.ats_db import initialize_ats_database

    if force and db_path.exists():
        db_path.unlink()
    if not seed_path.exists():
        raise typer.BadParameter(f"Missing seed SQL at {seed_path}")
    initialize_ats_database(db_path, seed_path)
    ensure_ats_seeded(db_path)
    typer.secho(f"ATS ready at {db_path.resolve()}", fg=typer.colors.GREEN)


@app.command()
def ingest(
    data_dir: Path = typer.Option(Path("data/raw"), "--data-dir", help="Folder containing PDF/txt/md."),
    chunking: ChunkStrategy = typer.Option(
        ChunkStrategy.RECURSIVE,
        "--chunking",
        case_sensitive=False,
    ),
    clear: bool = typer.Option(False, "--clear", help="Remove existing Chroma collection directory first."),
) -> None:
    """Chunk and embed documents into the local Chroma store."""
    count, _store = ingest_default_data_folder(
        root=data_dir,
        chunk_strategy=chunking.value,  # type: ignore[arg-type]
        clear_existing=clear,
    )
    typer.echo(f"Ingest complete: indexed {count} source file(s); chunk strategy={chunking.value}.")


@app.command()
def ask(
    query: str = typer.Argument(..., help="Recruiting or screening question."),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Print decision trace."),
    trace_file: Path | None = typer.Option(
        None,
        "--trace-file",
        help="Optional JSONL path for trace_steps",
    ),
) -> None:
    """Run the LangGraph agent once and emit structured JSON."""
    settings = get_settings()
    db_path = settings.ats_db_path
    if not db_path.exists():
        typer.secho("ATS not found; seeding bundled fixture.", fg=typer.colors.YELLOW)
        root = Path(__file__).resolve().parents[3]
        seed_path = root / "data/ats/seed.sql"
        from resume_capstone.tools.ats_db import initialize_ats_database

        initialize_ats_database(db_path, seed_path)

    result = run_agent_turn(query)
    final = result.get("final_response")
    typer.echo(json.dumps(final or {}, indent=2))
    if verbose:
        typer.echo("\n--- trace ---", err=True)
        typer.echo(json.dumps(result.get("trace_steps") or [], indent=2), err=True)
    if trace_file:
        trace_file.parent.mkdir(parents=True, exist_ok=True)
        trace_payload = {
            "user_query": query,
            "trace_steps": result.get("trace_steps") or [],
        }
        trace_file.write_text(json.dumps(trace_payload, indent=2), encoding="utf-8")
        typer.secho(f"Wrote trace to {trace_file}", fg=typer.colors.BLUE)


def main() -> None:
    """Console script entry."""
    app()


if __name__ == "__main__":
    main()
