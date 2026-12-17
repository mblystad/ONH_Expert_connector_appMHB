"""Small reproducible retrieval check using only the fictional demo corpus."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from app.demo_data import load_demo_documents
from app.index.builder import StaffIndexBuilder
from app.index.chunking import Chunker
from app.index.embeddings import SentenceTransformerBackend
from app.index.models import IndexPaths, StaffRecord
from app.index.vector_store import LocalVectorStore
from app.match_engine import MatchEngine, StaffDocument, extract_themes
from app.rag import EmbeddingRetriever, RetrievalQuery

QUERY_FILE = Path(__file__).resolve().parents[1] / "data" / "demo_queries.json"
TOP_K = 3


def keyword_rank(
    documents: dict[str, StaffDocument], themes: list[str]
) -> list[str]:
    slugs = {doc.profile.profile_url: slug for slug, doc in documents.items()}
    results = MatchEngine().rank(
        documents.values(),
        themes,
        department_filter=None,
        max_candidates=TOP_K,
    )
    return [slugs[result.staff.profile_url] for result in results if result.score > 0]


def build_embedding_retriever(
    documents: dict[str, StaffDocument], model_dir: Path, work_dir: Path
) -> EmbeddingRetriever:
    # A valid local sentence-transformer snapshot is mandatory. No model
    # downloads, fallback vectors, external services, or production staff.
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    embedder = SentenceTransformerBackend(str(model_dir), device="cpu")
    records = [
        StaffRecord(
            slug=slug,
            name=doc.profile.name,
            title="",
            department=doc.profile.department,
            profile_url=doc.profile.profile_url,
            summary=doc.combined_text,
            tags=doc.profile.tags,
        )
        for slug, doc in documents.items()
    ]
    paths = IndexPaths(work_dir)
    StaffIndexBuilder(paths=paths, chunker=Chunker(), embedder=embedder).build(records)
    store = LocalVectorStore(paths.vectors_dir)
    return EmbeddingRetriever(vector_store=store, embedder=embedder, min_score=0.0)


def run_benchmark(
    model_dir: Path | None = None, *, model_label: str | None = None
) -> dict[str, object]:
    documents = load_demo_documents()
    cases = json.loads(QUERY_FILE.read_text(encoding="utf-8"))
    if len(cases) != 12 or len({case["id"] for case in cases}) != 12:
        raise ValueError("Expected 12 distinct benchmark cases.")
    if any(case["expected"] not in documents for case in cases):
        raise ValueError("A benchmark label references an unknown demo profile.")

    model = None
    rows = []
    with TemporaryDirectory(prefix="onh-demo-index-") as temp:
        retriever = None
        if model_dir is not None:
            model_dir = model_dir.expanduser().resolve()
            weights = model_dir / "model.safetensors"
            if not weights.is_file() or not (model_dir / "modules.json").is_file():
                raise ValueError(
                    "--model-dir must contain a local SentenceTransformers "
                    "snapshot with modules.json and model.safetensors."
                )
            retriever = build_embedding_retriever(documents, model_dir, Path(temp))
            with weights.open("rb") as handle:
                checksum = hashlib.file_digest(handle, "sha256").hexdigest()
            model = {"label": model_label or model_dir.name, "weights_sha256": checksum}

        for case in cases:
            themes = extract_themes(case["query"])
            keyword = keyword_rank(documents, themes)
            embedding = None
            if retriever is not None:
                results = retriever.retrieve(
                    RetrievalQuery(text=" ".join(themes), top_k=TOP_K)
                )
                if not retriever.is_active:
                    raise RuntimeError(f"Embedding retrieval failed: {retriever.disabled_reason}")
                embedding = [item.staff_slug for item in results if item.score > 0]

            rows.append({
                **case,
                "themes": themes,
                "keyword_top_3": keyword,
                "keyword_hit": case["expected"] in keyword,
                "embedding_top_3": embedding,
                "embedding_hit": (
                    case["expected"] in embedding if embedding is not None else None
                ),
            })

    return {
        "corpus_profiles": len(documents),
        "queries": len(rows),
        "k": TOP_K,
        "keyword_hit_count": sum(row["keyword_hit"] for row in rows),
        "embedding_model": model,
        "embedding_hit_count": (
            sum(row["embedding_hit"] for row in rows) if model is not None else None
        ),
        "cases": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, help="Existing local model directory.")
    parser.add_argument("--model-label", help="Model identifier and revision for the report.")
    args = parser.parse_args()
    if args.model_label and args.model_dir is None:
        parser.error("--model-label requires --model-dir.")
    try:
        results = run_benchmark(args.model_dir, model_label=args.model_label)
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
