"""Verify the fictional benchmark labels and no-model reporting."""

import pytest

from scripts.benchmark_demo import run_benchmark


def test_keyword_benchmark_does_not_report_unrun_embeddings():
    results = run_benchmark()
    assert results["corpus_profiles"] == 8
    assert len(results["cases"]) == results["queries"] == 12
    assert results["embedding_hit_count"] is None
    assert results["embedding_model"] is None
    assert all(row["embedding_top_3"] is None for row in results["cases"])
    assert all(len(row["keyword_top_3"]) <= 3 for row in results["cases"])
    assert any(row["keyword_hit"] for row in results["cases"])


def test_missing_model_is_rejected_without_fallback(tmp_path):
    with pytest.raises(ValueError, match="local SentenceTransformers"):
        run_benchmark(tmp_path)
