# Fictional retrieval benchmark

There are [12 labelled Norwegian queries](../data/demo_queries.json) and eight
fictional profiles. Each query names one expected profile. Both backends receive
the same extracted themes. A hit means the expected profile is among the first
three positive-scoring results; shorter lists are valid and empty lists are misses.

| Retrieval path | Hit@3 |
| --- | ---: |
| Existing non-model matcher (TF-IDF, keyword counts, and tags) | 8/12 (66.7%) |
| Existing vector index and cosine retriever, with a real local multilingual MiniLM model | 11/12 (91.7%) |

Keyword misses: **q02**, **q04**, and **q06** returned no positive-scoring result;
**q08** ranked the social psychology profile rather than neurobiology. The model
retrieved the expected profiles for all four, but missed **q09**: the data
minimization query retrieved public health, research methods, and social psychology
rather than data ethics. [See every query, label, ranking and outcome](demo-benchmark-results.json).

These are core retrieval rankings, before the app's serving thresholds and without
a department filter, generated explanations, or a live staff corpus. The labels
and examples were created for this demo. This is a small sanity check, not
a held-out evaluation or evidence of real-world accuracy. The interactive offline
demo still uses the non-model matcher; it does not require this model.

## Reproduce

Install the normal core dependencies following the [README](../README.md), then run:

```sh
python -m scripts.benchmark_demo
```

Without a local model, the embedding results are reported as `null`, not zero or
as a substitute. For the comparison, use a complete local SentenceTransformers
snapshot (configuration, tokenizer and pooling files, and `model.safetensors`).
The recorded run used Linux / Python 3.12, CPU PyTorch 2.6.0, SentenceTransformers
3.0.1, Transformers 4.48.3, and this pinned model:
[paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/tree/e8f8c211226b894fcb81acc59f3b34ba3efd5f42).

Use the optional benchmark dependency list. The recorded Linux CPU setup was:

```sh
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements-benchmark.txt
```

The initial download is separate from evaluation and contains only model files,
not the corpus or queries:

```sh
hf download sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 \
  --revision e8f8c211226b894fcb81acc59f3b34ba3efd5f42 \
  --include '*.json' '*.txt' '*.model' 'model.safetensors' --local-dir /path/to/model

python -m scripts.benchmark_demo --model-dir /path/to/model \
  --model-label 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2@e8f8c211226b894fcb81acc59f3b34ba3efd5f42'
```

The runner activates Hugging Face and Transformers offline mode, builds an
isolated temporary index, and hashes the local model weights for the JSON
report. It does not load the production corpus, call Ollama, or fall back to
dummy vectors if the model fails.
