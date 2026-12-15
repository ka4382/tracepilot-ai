# Retrieval Ablation Evaluation
Total labelled queries: 24

| Mode | Recall@3 | Recall@5 | MRR | Lexical MRR | Semantic MRR | Semantic Recall@3 | Mean ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| lexical_bm25 | 0.750 | 0.792 | 0.682 | 1.000 | 0.455 | 0.571 | 0.23 |
| hashing_vector | 0.667 | 0.708 | 0.573 | 0.900 | 0.339 | 0.429 | 0.14 |
| hybrid_hashing | 0.750 | 0.792 | 0.712 | 1.000 | 0.506 | 0.571 | 0.18 |
| neural_minilm | 0.917 | 0.958 | 0.858 | 1.000 | 0.756 | 0.857 | 17.80 |
| hybrid_neural | 0.958 | 0.958 | 0.868 | 1.000 | 0.774 | 0.929 | 14.91 |
