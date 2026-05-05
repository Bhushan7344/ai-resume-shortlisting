from __future__ import annotations

from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document


def _load_one(path: Path) -> list[Document]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return PyPDFLoader(str(path)).load()
    if suffix in {".txt", ".md"}:
        return TextLoader(str(path), encoding="utf-8").load()
    return []


def load_documents(paths: list[Path] | Path) -> list[Document]:
    """Load PDF or text/md files into LangChain Documents with source metadata."""

    if isinstance(paths, Path):
        path_list = [paths]
    else:
        path_list = paths
    out: list[Document] = []
    for p in path_list:
        if not p.exists():
            continue
        docs = _load_one(p)
        for d in docs:
            meta = dict(d.metadata)
            meta.setdefault("source_path", str(p.resolve()))
            base = meta.get("source") or str(p.name)
            doc_id = f"{base}#p{meta.get('page', 0)}"
            meta["doc_id"] = doc_id
            out.append(Document(page_content=d.page_content, metadata=meta))
    return out


def iter_data_raw_files(root: Path) -> list[Path]:
    if not root.is_dir():
        return []
    paths: list[Path] = []
    for suffix in ("*.pdf", "*.txt", "*.md"):
        paths.extend(sorted(root.glob(suffix)))
    return paths


def load_data_raw_folder(root: Path = Path("data/raw")) -> list[Document]:
    return load_documents(iter_data_raw_files(root))
