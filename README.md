# Smart Marketplace Search and Real-Time Analytics System

**Course:** Algorithm Engineering for Data Systems (`26CS5206E`) | KL Deemed to be University  
**Scope:** Complete execution covering **Modules 1–6 (CO1–CO6, Sessions 1–36, Milestones M1–M6)** using the **Python standard library only** (`Python 3.8+`) plus an interactive web dashboard.

## Project Structure

| Folder | Module & Focus | Sessions | Milestone |
|---|---|---|---|
| `CO1/` | Computational Models & Hardware-Aware Analysis | Sessions 1–6 | `M1` (`Session6/milestone_m1.py`) |
| `CO2/` | Advanced Data Structures (Exact Range, Versions, Strings, Trees, Offline) | Sessions 7–12 | `M2` (`Session12/experiment.py`) |
| `CO3/` | Probabilistic Data Structures (Bloom, Cuckoo, HLL, CMS, t-digest, LSH, Heavy Hitters) | Sessions 13–18 | `M3` (`Session18/milestone_m3.py`) |
| `CO4/` | Vector Search & High-Dimensional Similarity (Exact, LSH, KD/Ball Trees, HNSW, IVF-PQ) | Sessions 19–24 | `M4` (`Session24/milestone_m4.py`) |
| `CO5/` | Streaming & Online Algorithms (Bounded State, Windows, Reservoir, Joins, Drift, M5) | Sessions 25–30 | `M5` (`Session30/milestone_m5.py`) |
| `CO6/` | Production Search & Retrieval (Inverted Index, BM25, RRF, Reranker, Cache, Shards, M6) | Sessions 31–36 | `M6` (`Session36/milestone_m6.py`) |
| `benchmarks/` | Reproducible CSV outputs (`session1_results.csv` .. `session36_m6_results.csv`) | All 36 | — |
| `dashboard/` | Interactive 36-Session UI/UX Hub + Live Marketplace Prototype (`index.html`) | All 36 | — |

## Quick Start

### 1. Run all 36 sessions & unit tests in one command
```powershell
python run_all_sessions.py
```

### 2. Open the Interactive UI/UX Dashboard
Open `dashboard/index.html` directly in Chrome/Edge, or run a local static server from the repo root:
```powershell
python -m http.server 8080
# Then open http://localhost:8080/dashboard/
```

Result labels used everywhere: **MEASURED** (wall-clock timing via `time.perf_counter`), **COUNTED** (exact operation counts), **SIMULATED** (modelled I/O or shard/disk pages), **THEORETICAL** (derived analytical bounds).
