// Auto-generated from verified benchmarks/*.csv (36 sessions)
window.BENCHMARKS_SNAPSHOT = {
  "session10_results.csv": [
    {
      "n": 20,
      "total_states": 440,
      "total_transitions": 732,
      "build_ms": 0.61,
      "query_us": 12.2,
      "matches_found": 14,
      "matches_oracle": "True"
    },
    {
      "n": 100,
      "total_states": 2643,
      "total_transitions": 4559,
      "build_ms": 6.57,
      "query_us": 69.23,
      "matches_found": 44,
      "matches_oracle": "True"
    },
    {
      "n": 300,
      "total_states": 8260,
      "total_transitions": 14252,
      "build_ms": 12.09,
      "query_us": 161.19,
      "matches_found": 109,
      "matches_oracle": "True"
    }
  ],
  "session11_results.csv": [
    {
      "query": "Gaming->Flagship",
      "hld_sum": 570,
      "naive_sum": 570,
      "agrees": "True",
      "hld_us": 1.19,
      "naive_us": 1.93
    },
    {
      "query": "Office->Budget",
      "hld_sum": 580,
      "naive_sum": 580,
      "agrees": "True",
      "hld_us": 1.57,
      "naive_us": 1.74
    },
    {
      "query": "Gaming->Office",
      "hld_sum": 400,
      "naive_sum": 400,
      "agrees": "True",
      "hld_us": 0.71,
      "naive_us": 1.49
    },
    {
      "query": "Laptops->Flagship",
      "hld_sum": 490,
      "naive_sum": 490,
      "agrees": "True",
      "hld_us": 1.1,
      "naive_us": 1.5
    }
  ],
  "session12_m2_results.csv": [
    {
      "n": 50,
      "queries": 20,
      "block_size": 7,
      "naive_us": 5.64,
      "mo_us": 72.66,
      "block_us": 21.65,
      "mo_speedup": 0.08,
      "all_correct": "True"
    },
    {
      "n": 200,
      "queries": 20,
      "block_size": 14,
      "naive_us": 11.91,
      "mo_us": 113.38,
      "block_us": 36.85,
      "mo_speedup": 0.11,
      "all_correct": "True"
    },
    {
      "n": 1000,
      "queries": 20,
      "block_size": 31,
      "naive_us": 38.92,
      "mo_us": 581.46,
      "block_us": 97.25,
      "mo_speedup": 0.07,
      "all_correct": "True"
    }
  ],
  "session13_results.csv": [
    {
      "variant": "Bloom(p=0.05)",
      "n_items": 1000,
      "target_fpr": 0.05,
      "observed_fpr": 0.0545,
      "false_negatives": 0,
      "memory_bytes": 780,
      "supports_delete": "False",
      "time_us": 14563.1
    },
    {
      "variant": "Bloom(p=0.01)",
      "n_items": 1000,
      "target_fpr": 0.01,
      "observed_fpr": 0.0115,
      "false_negatives": 0,
      "memory_bytes": 1199,
      "supports_delete": "False",
      "time_us": 15843.3
    },
    {
      "variant": "Bloom(p=0.001)",
      "n_items": 1000,
      "target_fpr": 0.001,
      "observed_fpr": 0.001,
      "false_negatives": 0,
      "memory_bytes": 1798,
      "supports_delete": "False",
      "time_us": 18780.2
    },
    {
      "variant": "ScalableBloom(4 slices)",
      "n_items": 1000,
      "target_fpr": 0.01,
      "observed_fpr": 0.0225,
      "false_negatives": 0,
      "memory_bytes": 2412,
      "supports_delete": "False",
      "time_us": 63897.3
    },
    {
      "variant": "CountingBloom(p=0.01)",
      "n_items": 900,
      "target_fpr": 0.01,
      "observed_fpr": 0.007,
      "false_negatives": 0,
      "memory_bytes": 4793,
      "supports_delete": "True",
      "time_us": 15424.2
    },
    {
      "variant": "Cuckoo(reloc=1)",
      "n_items": 900,
      "target_fpr": 0.002,
      "observed_fpr": 0.0005,
      "false_negatives": 0,
      "memory_bytes": 3072,
      "supports_delete": "True",
      "time_us": 18399.2
    }
  ],
  "session14_results.csv": [
    {
      "precision_p": 6,
      "registers_m": 64,
      "memory_bytes": 48,
      "exact_distinct": 4902,
      "sample_estimate": 4226.9,
      "mean_rel_error_pct": 8.44,
      "theory_std_err_pct": 13.0,
      "tiny_n25_err_pct": 7.83,
      "merge_err_pct": 1.29
    },
    {
      "precision_p": 8,
      "registers_m": 256,
      "memory_bytes": 192,
      "exact_distinct": 4902,
      "sample_estimate": 4954.8,
      "mean_rel_error_pct": 3.39,
      "theory_std_err_pct": 6.5,
      "tiny_n25_err_pct": 5.23,
      "merge_err_pct": 2.63
    },
    {
      "precision_p": 10,
      "registers_m": 1024,
      "memory_bytes": 768,
      "exact_distinct": 4902,
      "sample_estimate": 4993.4,
      "mean_rel_error_pct": 1.51,
      "theory_std_err_pct": 3.25,
      "tiny_n25_err_pct": 1.24,
      "merge_err_pct": 0.22
    },
    {
      "precision_p": 12,
      "registers_m": 4096,
      "memory_bytes": 3072,
      "exact_distinct": 4902,
      "sample_estimate": 4910.9,
      "mean_rel_error_pct": 1.3,
      "theory_std_err_pct": 1.62,
      "tiny_n25_err_pct": 0.31,
      "merge_err_pct": 0.11
    }
  ],
  "session15_results.csv": [
    {
      "epsilon": 0.02,
      "delta": 0.05,
      "width": 136,
      "depth": 3,
      "memory_bytes": 3264,
      "top_query_err": 8,
      "rare_query_err": 3,
      "mean_top50_err": 8.84,
      "eps_N_bound": 200.02,
      "one_sided_ok": "True"
    },
    {
      "epsilon": 0.01,
      "delta": 0.01,
      "width": 272,
      "depth": 5,
      "memory_bytes": 10880,
      "top_query_err": 0,
      "rare_query_err": 0,
      "mean_top50_err": 0.8,
      "eps_N_bound": 100.01,
      "one_sided_ok": "True"
    },
    {
      "epsilon": 0.005,
      "delta": 0.005,
      "width": 544,
      "depth": 6,
      "memory_bytes": 26112,
      "top_query_err": 0,
      "rare_query_err": 0,
      "mean_top50_err": 0.0,
      "eps_N_bound": 50.01,
      "one_sided_ok": "True"
    },
    {
      "epsilon": 0.002,
      "delta": 0.001,
      "width": 1360,
      "depth": 7,
      "memory_bytes": 76160,
      "top_query_err": 0,
      "rare_query_err": 0,
      "mean_top50_err": 0.0,
      "eps_N_bound": 20.0,
      "one_sided_ok": "True"
    }
  ],
  "session16_results.csv": [
    {
      "compression": 20,
      "centroids": 12,
      "memory_bytes": 192,
      "exact_p50_ms": 18.4,
      "td_p50_ms": 18.43,
      "p50_err_ms": 0.03,
      "exact_p95_ms": 195.63,
      "td_p95_ms": 186.91,
      "p95_err_ms": 8.72,
      "exact_p99_ms": 372.86,
      "td_p99_ms": 363.7,
      "p99_err_ms": 9.17
    },
    {
      "compression": 50,
      "centroids": 30,
      "memory_bytes": 480,
      "exact_p50_ms": 18.4,
      "td_p50_ms": 18.42,
      "p50_err_ms": 0.02,
      "exact_p95_ms": 195.63,
      "td_p95_ms": 190.4,
      "p95_err_ms": 5.22,
      "exact_p99_ms": 372.86,
      "td_p99_ms": 368.83,
      "p99_err_ms": 4.03
    },
    {
      "compression": 100,
      "centroids": 59,
      "memory_bytes": 944,
      "exact_p50_ms": 18.4,
      "td_p50_ms": 18.42,
      "p50_err_ms": 0.02,
      "exact_p95_ms": 195.63,
      "td_p95_ms": 194.2,
      "p95_err_ms": 1.43,
      "exact_p99_ms": 372.86,
      "td_p99_ms": 372.32,
      "p99_err_ms": 0.55
    },
    {
      "compression": 200,
      "centroids": 117,
      "memory_bytes": 1872,
      "exact_p50_ms": 18.4,
      "td_p50_ms": 18.41,
      "p50_err_ms": 0.01,
      "exact_p95_ms": 195.63,
      "td_p95_ms": 194.09,
      "p95_err_ms": 1.53,
      "exact_p99_ms": 372.86,
      "td_p99_ms": 372.43,
      "p99_err_ms": 0.43
    }
  ],
  "session17_results.csv": [
    {
      "method": "MinHash+LSH(b=8,r=8)",
      "candidates_found": 3,
      "true_positives": 3,
      "precision": 1.0,
      "recall": 0.6,
      "verified_matches": 3
    },
    {
      "method": "MinHash+LSH(b=16,r=4)",
      "candidates_found": 5,
      "true_positives": 5,
      "precision": 1.0,
      "recall": 1.0,
      "verified_matches": 5
    },
    {
      "method": "MinHash+LSH(b=32,r=2)",
      "candidates_found": 9,
      "true_positives": 5,
      "precision": 0.556,
      "recall": 1.0,
      "verified_matches": 5
    },
    {
      "method": "SimHash(hamming<=6)",
      "candidates_found": 1,
      "true_positives": 1,
      "precision": 1.0,
      "recall": 0.2,
      "verified_matches": 1
    },
    {
      "method": "SimHash(hamming<=10)",
      "candidates_found": 3,
      "true_positives": 3,
      "precision": 1.0,
      "recall": 0.6,
      "verified_matches": 3
    },
    {
      "method": "SimHash(hamming<=14)",
      "candidates_found": 5,
      "true_positives": 5,
      "precision": 1.0,
      "recall": 1.0,
      "verified_matches": 5
    }
  ],
  "session18_m3_results.csv": [
    {
      "k_counters": 5,
      "stream_len": 15000,
      "threshold_N_over_k": 3000.0,
      "mg_top5_recall": 0.2,
      "ss_top5_recall": 0.6,
      "mg_top1_err": 2523,
      "ss_top1_err": 0,
      "exact_top1": "Prod-1"
    },
    {
      "k_counters": 10,
      "stream_len": 15000,
      "threshold_N_over_k": 1500.0,
      "mg_top5_recall": 0.8,
      "ss_top5_recall": 0.8,
      "mg_top1_err": 1016,
      "ss_top1_err": 0,
      "exact_top1": "Prod-1"
    },
    {
      "k_counters": 20,
      "stream_len": 15000,
      "threshold_N_over_k": 750.0,
      "mg_top5_recall": 1.0,
      "ss_top5_recall": 1.0,
      "mg_top1_err": 383,
      "ss_top1_err": 0,
      "exact_top1": "Prod-1"
    },
    {
      "k_counters": 40,
      "stream_len": 15000,
      "threshold_N_over_k": 375.0,
      "mg_top5_recall": 1.0,
      "ss_top5_recall": 1.0,
      "mg_top1_err": 136,
      "ss_top1_err": 0,
      "exact_top1": "Prod-1"
    }
  ],
  "session19_results.csv": [
    {
      "n": 100,
      "dim": 8,
      "k": 10,
      "query_time_us": 175.09,
      "contrast_ratio": 1.4144
    },
    {
      "n": 100,
      "dim": 32,
      "k": 10,
      "query_time_us": 486.92,
      "contrast_ratio": 0.6227
    },
    {
      "n": 100,
      "dim": 128,
      "k": 10,
      "query_time_us": 2003.91,
      "contrast_ratio": 0.271
    },
    {
      "n": 500,
      "dim": 8,
      "k": 10,
      "query_time_us": 1000.64,
      "contrast_ratio": 2.2584
    },
    {
      "n": 500,
      "dim": 32,
      "k": 10,
      "query_time_us": 2690.17,
      "contrast_ratio": 0.6523
    },
    {
      "n": 500,
      "dim": 128,
      "k": 10,
      "query_time_us": 9644.06,
      "contrast_ratio": 0.3194
    },
    {
      "n": 1000,
      "dim": 8,
      "k": 10,
      "query_time_us": 2221.47,
      "contrast_ratio": 3.3817
    },
    {
      "n": 1000,
      "dim": 32,
      "k": 10,
      "query_time_us": 5500.31,
      "contrast_ratio": 0.7577
    },
    {
      "n": 1000,
      "dim": 128,
      "k": 10,
      "query_time_us": 23796.46,
      "contrast_ratio": 0.3602
    }
  ],
  "session1_results.csv": [
    {
      "n": 20,
      "matches": 10,
      "oracle_agrees": "True",
      "block_scan_agrees": "True",
      "records_examined": 20,
      "total_comparisons": 47,
      "block_reads_simulated": 5,
      "block_reads_theory": 5,
      "median_time_us_measured": 3.9,
      "min_time_us_measured": 3.8
    },
    {
      "n": 100,
      "matches": 22,
      "oracle_agrees": "True",
      "block_scan_agrees": "True",
      "records_examined": 100,
      "total_comparisons": 171,
      "block_reads_simulated": 25,
      "block_reads_theory": 25,
      "median_time_us_measured": 14.4,
      "min_time_us_measured": 14.2
    },
    {
      "n": 1000,
      "matches": 164,
      "oracle_agrees": "True",
      "block_scan_agrees": "True",
      "records_examined": 1000,
      "total_comparisons": 1563,
      "block_reads_simulated": 250,
      "block_reads_theory": 250,
      "median_time_us_measured": 166.35,
      "min_time_us_measured": 161.4
    }
  ],
  "session20_results.csv": [
    {
      "family": "RandomHyperplane(Cosine)",
      "tables": 4,
      "avg_candidates": 64.4,
      "recall_at_10": 0.307,
      "query_us": 600.53
    },
    {
      "family": "p-Stable(L2)",
      "tables": 4,
      "avg_candidates": 76.9,
      "recall_at_10": 0.273,
      "query_us": 484.39
    },
    {
      "family": "RandomHyperplane(Cosine)",
      "tables": 8,
      "avg_candidates": 124.2,
      "recall_at_10": 0.627,
      "query_us": 907.02
    },
    {
      "family": "p-Stable(L2)",
      "tables": 8,
      "avg_candidates": 127.9,
      "recall_at_10": 0.44,
      "query_us": 822.57
    },
    {
      "family": "RandomHyperplane(Cosine)",
      "tables": 16,
      "avg_candidates": 209.2,
      "recall_at_10": 0.82,
      "query_us": 1689.54
    },
    {
      "family": "p-Stable(L2)",
      "tables": 16,
      "avg_candidates": 220.3,
      "recall_at_10": 0.72,
      "query_us": 1221.96
    }
  ],
  "session21_results.csv": [
    {
      "dim": 2,
      "n": 600,
      "kd_nodes_visited_pct": 4.8,
      "ball_examined_pct": 4.1,
      "kd_us": 37.9,
      "ball_us": 134.72,
      "linear_scan_us": 587.53
    },
    {
      "dim": 4,
      "n": 600,
      "kd_nodes_visited_pct": 17.7,
      "ball_examined_pct": 18.3,
      "kd_us": 187.71,
      "ball_us": 557.47,
      "linear_scan_us": 744.02
    },
    {
      "dim": 8,
      "n": 600,
      "kd_nodes_visited_pct": 86.6,
      "ball_examined_pct": 71.5,
      "kd_us": 986.31,
      "ball_us": 1803.67,
      "linear_scan_us": 1389.85
    },
    {
      "dim": 16,
      "n": 600,
      "kd_nodes_visited_pct": 99.8,
      "ball_examined_pct": 100.0,
      "kd_us": 2425.2,
      "ball_us": 3246.85,
      "linear_scan_us": 2147.01
    },
    {
      "dim": 32,
      "n": 600,
      "kd_nodes_visited_pct": 100.0,
      "ball_examined_pct": 100.0,
      "kd_us": 3629.69,
      "ball_us": 5858.93,
      "linear_scan_us": 3252.43
    },
    {
      "dim": 64,
      "n": 600,
      "kd_nodes_visited_pct": 100.0,
      "ball_examined_pct": 100.0,
      "kd_us": 6445.2,
      "ball_us": 11880.61,
      "linear_scan_us": 6228.16
    }
  ],
  "session22_results.csv": [
    {
      "index": "HNSW(M=8)",
      "ef_search": 10,
      "build_ms": 960.5,
      "query_us": 643.56,
      "recall_at_10": 0.873,
      "sim_disk_pages": 69.9,
      "vector_mem_kb": 50.0
    },
    {
      "index": "HNSW(M=8)",
      "ef_search": 20,
      "build_ms": 960.5,
      "query_us": 945.28,
      "recall_at_10": 0.96,
      "sim_disk_pages": 84.7,
      "vector_mem_kb": 50.0
    },
    {
      "index": "HNSW(M=8)",
      "ef_search": 40,
      "build_ms": 960.5,
      "query_us": 1338.7,
      "recall_at_10": 0.98,
      "sim_disk_pages": 94.8,
      "vector_mem_kb": 50.0
    },
    {
      "index": "HNSW(M=8)",
      "ef_search": 80,
      "build_ms": 960.5,
      "query_us": 2163.97,
      "recall_at_10": 1.0,
      "sim_disk_pages": 99.4,
      "vector_mem_kb": 50.0
    }
  ],
  "session23_results.csv": [
    {
      "pq_subspaces": 2,
      "nprobe": 1,
      "recall_at_10": 0.213,
      "recon_mse": 10.102,
      "compressed_bytes": 800,
      "raw_bytes": 25600,
      "query_us": 261.93
    },
    {
      "pq_subspaces": 2,
      "nprobe": 2,
      "recall_at_10": 0.18,
      "recon_mse": 10.102,
      "compressed_bytes": 800,
      "raw_bytes": 25600,
      "query_us": 505.87
    },
    {
      "pq_subspaces": 2,
      "nprobe": 4,
      "recall_at_10": 0.193,
      "recon_mse": 10.102,
      "compressed_bytes": 800,
      "raw_bytes": 25600,
      "query_us": 1129.03
    },
    {
      "pq_subspaces": 4,
      "nprobe": 1,
      "recall_at_10": 0.267,
      "recon_mse": 6.801,
      "compressed_bytes": 1600,
      "raw_bytes": 25600,
      "query_us": 284.41
    },
    {
      "pq_subspaces": 4,
      "nprobe": 2,
      "recall_at_10": 0.28,
      "recon_mse": 6.801,
      "compressed_bytes": 1600,
      "raw_bytes": 25600,
      "query_us": 671.86
    },
    {
      "pq_subspaces": 4,
      "nprobe": 4,
      "recall_at_10": 0.287,
      "recon_mse": 6.801,
      "compressed_bytes": 1600,
      "raw_bytes": 25600,
      "query_us": 1143.38
    },
    {
      "pq_subspaces": 8,
      "nprobe": 1,
      "recall_at_10": 0.347,
      "recon_mse": 3.214,
      "compressed_bytes": 3200,
      "raw_bytes": 25600,
      "query_us": 411.61
    },
    {
      "pq_subspaces": 8,
      "nprobe": 2,
      "recall_at_10": 0.447,
      "recon_mse": 3.214,
      "compressed_bytes": 3200,
      "raw_bytes": 25600,
      "query_us": 777.87
    },
    {
      "pq_subspaces": 8,
      "nprobe": 4,
      "recall_at_10": 0.493,
      "recon_mse": 3.214,
      "compressed_bytes": 3200,
      "raw_bytes": 25600,
      "query_us": 1228.32
    }
  ],
  "session24_m4_results.csv": [
    {
      "filter_max_price": 60000,
      "prefilter_results": 10,
      "postfilter_results": 10,
      "postfilter_recall_vs_pre": 1.0,
      "prefilter_us": 1338.1,
      "postfilter_us": 7298.4
    },
    {
      "filter_max_price": 35000,
      "prefilter_results": 10,
      "postfilter_results": 6,
      "postfilter_recall_vs_pre": 0.6,
      "prefilter_us": 1077.6,
      "postfilter_us": 8342.0
    },
    {
      "filter_max_price": 15000,
      "prefilter_results": 10,
      "postfilter_results": 0,
      "postfilter_recall_vs_pre": 0.0,
      "prefilter_us": 529.9,
      "postfilter_us": 6776.9
    }
  ],
  "session25_results.csv": [
    {
      "stream_events": 1000,
      "bounded_state_bytes": 13312,
      "raw_retained_bytes": 160000,
      "memory_ratio_raw_to_bounded": 12.02,
      "throughput_eps": 30647,
      "est_unique_users": 198,
      "p95_ms": 107.34
    },
    {
      "stream_events": 5000,
      "bounded_state_bytes": 13360,
      "raw_retained_bytes": 800000,
      "memory_ratio_raw_to_bounded": 59.88,
      "throughput_eps": 31244,
      "est_unique_users": 988,
      "p95_ms": 112.02
    },
    {
      "stream_events": 15000,
      "bounded_state_bytes": 13360,
      "raw_retained_bytes": 2400000,
      "memory_ratio_raw_to_bounded": 179.64,
      "throughput_eps": 34705,
      "est_unique_users": 3199,
      "p95_ms": 101.1
    },
    {
      "stream_events": 30000,
      "bounded_state_bytes": 13360,
      "raw_retained_bytes": 4800000,
      "memory_ratio_raw_to_bounded": 359.28,
      "throughput_eps": 35850,
      "est_unique_users": 6084,
      "p95_ms": 100.65
    }
  ],
  "session26_results.csv": [
    {
      "segment": "items_0..9",
      "expected_prob": 0.2,
      "observed_prob": 0.2017,
      "abs_diff": 0.0017,
      "window_boundary_ok": "True"
    },
    {
      "segment": "items_10..19",
      "expected_prob": 0.2,
      "observed_prob": 0.1972,
      "abs_diff": 0.0028,
      "window_boundary_ok": "True"
    },
    {
      "segment": "items_20..29",
      "expected_prob": 0.2,
      "observed_prob": 0.1966,
      "abs_diff": 0.0034,
      "window_boundary_ok": "True"
    },
    {
      "segment": "items_30..39",
      "expected_prob": 0.2,
      "observed_prob": 0.2024,
      "abs_diff": 0.0024,
      "window_boundary_ok": "True"
    },
    {
      "segment": "items_40..49",
      "expected_prob": 0.2,
      "observed_prob": 0.2021,
      "abs_diff": 0.0021,
      "window_boundary_ok": "True"
    }
  ],
  "session27_results.csv": [
    {
      "experiment": "Lifetime Merge (A U B)",
      "exact_count": 2090,
      "fm_estimate": 3148.6,
      "hll_estimate": 2030.3,
      "hll_rel_err_pct": 2.86,
      "active_buckets": 1
    },
    {
      "experiment": "Window60s(bucket=5s)",
      "exact_count": 55,
      "fm_estimate": "-",
      "hll_estimate": 54.4,
      "hll_rel_err_pct": 1.05,
      "active_buckets": 13
    },
    {
      "experiment": "Window60s(bucket=10s)",
      "exact_count": 55,
      "fm_estimate": "-",
      "hll_estimate": 54.4,
      "hll_rel_err_pct": 1.05,
      "active_buckets": 7
    },
    {
      "experiment": "Window60s(bucket=20s)",
      "exact_count": 55,
      "fm_estimate": "-",
      "hll_estimate": 54.4,
      "hll_rel_err_pct": 1.05,
      "active_buckets": 4
    }
  ],
  "session28_results.csv": [
    {
      "cms_epsilon": 0.02,
      "exact_join_size": 630912,
      "sketch_join_size": 653767,
      "join_rel_err_pct": 3.62,
      "exact_union": 1600,
      "est_union": 1579.4,
      "exact_inter": 400,
      "est_inter": 419.5
    },
    {
      "cms_epsilon": 0.01,
      "exact_join_size": 630912,
      "sketch_join_size": 640489,
      "join_rel_err_pct": 1.52,
      "exact_union": 1600,
      "est_union": 1579.4,
      "exact_inter": 400,
      "est_inter": 419.5
    },
    {
      "cms_epsilon": 0.005,
      "exact_join_size": 630912,
      "sketch_join_size": 632833,
      "join_rel_err_pct": 0.3,
      "exact_union": 1600,
      "est_union": 1579.4,
      "exact_inter": 400,
      "est_inter": 419.5
    }
  ],
  "session29_results.csv": [
    {
      "cache_capacity": 2,
      "lru_faults": 143,
      "opt_faults": 99,
      "competitive_ratio": 1.44,
      "lru_hit_rate": 0.523,
      "drift_threshold": 0.15,
      "detection_delay_steps": 50,
      "false_alarms": 0
    },
    {
      "cache_capacity": 3,
      "lru_faults": 62,
      "opt_faults": 39,
      "competitive_ratio": 1.59,
      "lru_hit_rate": 0.793,
      "drift_threshold": 0.25,
      "detection_delay_steps": 15,
      "false_alarms": 0
    },
    {
      "cache_capacity": 4,
      "lru_faults": 8,
      "opt_faults": 8,
      "competitive_ratio": 1.0,
      "lru_hit_rate": 0.973,
      "drift_threshold": 0.35,
      "detection_delay_steps": 32,
      "false_alarms": 0
    }
  ],
  "session2_results.csv": [
    {
      "n": 1000,
      "contiguous_us": 48.9,
      "indirect_us": 55.25,
      "slowdown_ratio": 1.13,
      "branch_heavy_us": 66.3,
      "branch_light_us": 76.05
    },
    {
      "n": 5000,
      "contiguous_us": 237.85,
      "indirect_us": 394.8,
      "slowdown_ratio": 1.66,
      "branch_heavy_us": 446.85,
      "branch_light_us": 454.1
    },
    {
      "n": 10000,
      "contiguous_us": 1382.75,
      "indirect_us": 2792.85,
      "slowdown_ratio": 2.02,
      "branch_heavy_us": 823.55,
      "branch_light_us": 736.15
    }
  ],
  "session30_m5_results.csv": [
    {
      "total_input_events": 3090,
      "accepted": 3000,
      "duplicates_dropped": 50,
      "late_dropped": 40,
      "lifetime_users_hll": 491,
      "recent_users_hll": 252,
      "p95_latency_ms": 101.31,
      "top_recent_query": "headphones",
      "drift_triggered_at": 1526,
      "state_bytes": 41106,
      "elapsed_ms": 240.13
    }
  ],
  "session31_results.csv": [
    {
      "n": 20,
      "vocab_terms": 66,
      "build_us": 330.3,
      "query_us": 9.1,
      "skip_comps": 0,
      "raw_postings_bytes": 348,
      "vbyte_bytes": 87,
      "compression_ratio": 4.0,
      "codec_roundtrip_ok": "True",
      "skiplist_ok": "True"
    },
    {
      "n": 100,
      "vocab_terms": 107,
      "build_us": 736.0,
      "query_us": 112.4,
      "skip_comps": 99,
      "raw_postings_bytes": 1200,
      "vbyte_bytes": 300,
      "compression_ratio": 4.0,
      "codec_roundtrip_ok": "True",
      "skiplist_ok": "True"
    },
    {
      "n": 1000,
      "vocab_terms": 1007,
      "build_us": 6804.0,
      "query_us": 844.5,
      "skip_comps": 998,
      "raw_postings_bytes": 12000,
      "vbyte_bytes": 3873,
      "compression_ratio": 3.1,
      "codec_roundtrip_ok": "True",
      "skiplist_ok": "True"
    }
  ],
  "session32_results.csv": [
    {
      "stemming": "False",
      "controlled_synonyms": "False",
      "fixture20_hits": 10,
      "top_hit_id": 12,
      "top_score": 3.187,
      "n1000_query_us": 370.66,
      "filters_respected": "True"
    },
    {
      "stemming": "True",
      "controlled_synonyms": "False",
      "fixture20_hits": 10,
      "top_hit_id": 12,
      "top_score": 3.187,
      "n1000_query_us": 440.5,
      "filters_respected": "True"
    },
    {
      "stemming": "True",
      "controlled_synonyms": "True",
      "fixture20_hits": 10,
      "top_hit_id": 12,
      "top_score": 5.927,
      "n1000_query_us": 365.03,
      "filters_respected": "True"
    }
  ],
  "session33_results.csv": [
    {
      "k_rrf": 20,
      "lexical_mrr5": 1.0,
      "vector_mrr5": 1.0,
      "hybrid_rrf_mrr5": 1.0,
      "avg_query_us": 162.73
    },
    {
      "k_rrf": 60,
      "lexical_mrr5": 1.0,
      "vector_mrr5": 1.0,
      "hybrid_rrf_mrr5": 1.0,
      "avg_query_us": 142.68
    },
    {
      "k_rrf": 100,
      "lexical_mrr5": 1.0,
      "vector_mrr5": 1.0,
      "hybrid_rrf_mrr5": 1.0,
      "avg_query_us": 140.5
    }
  ],
  "session34_results.csv": [
    {
      "stage": "Cold Stage-1 Hybrid (RRF)",
      "latency_us": 2299.4,
      "cache_hit": "False",
      "invalidation_ok": "True"
    },
    {
      "stage": "Cold Stage-2 Reranker",
      "latency_us": 1727.2,
      "cache_hit": "False",
      "invalidation_ok": "True"
    },
    {
      "stage": "Cold End-to-End Total",
      "latency_us": 4026.6,
      "cache_hit": "False",
      "invalidation_ok": "True"
    },
    {
      "stage": "Warm Version-Aware Cache",
      "latency_us": 4.3,
      "cache_hit": "True",
      "invalidation_ok": "True"
    }
  ],
  "session35_results.csv": [
    {
      "scenario": "3 Shards Healthy",
      "shards": 3,
      "failovers_triggered": 0,
      "matches_unsharded": "True",
      "mean_mrr_10": 0.778,
      "mean_ndcg_10": 0.759
    },
    {
      "scenario": "Shard-1 Primary Down (Failover)",
      "shards": 3,
      "failovers_triggered": 3,
      "matches_unsharded": "True",
      "mean_mrr_10": 0.778,
      "mean_ndcg_10": 0.759
    }
  ],
  "session36_m6_results.csv": [
    {
      "variant": "baseline",
      "mean_mrr_5": 0.833,
      "mean_ndcg_5": 0.586,
      "avg_query_us": 28.73,
      "analytics_events": 500,
      "stream_users_hll": 77
    },
    {
      "variant": "lexical",
      "mean_mrr_5": 1.0,
      "mean_ndcg_5": 0.626,
      "avg_query_us": 248.47,
      "analytics_events": 500,
      "stream_users_hll": 77
    },
    {
      "variant": "vector",
      "mean_mrr_5": 1.0,
      "mean_ndcg_5": 0.907,
      "avg_query_us": 197.77,
      "analytics_events": 500,
      "stream_users_hll": 77
    },
    {
      "variant": "hybrid",
      "mean_mrr_5": 1.0,
      "mean_ndcg_5": 0.859,
      "avg_query_us": 164.57,
      "analytics_events": 500,
      "stream_users_hll": 77
    },
    {
      "variant": "reranked",
      "mean_mrr_5": 1.0,
      "mean_ndcg_5": 0.859,
      "avg_query_us": 717.5,
      "analytics_events": 500,
      "stream_users_hll": 77
    }
  ],
  "session3_results.csv": [
    {
      "n": 16,
      "resize_count": 4,
      "total_copies": 15,
      "amortised_copies": 0.9375,
      "median_time_us": 4.1,
      "time_per_append_us": 0.2562
    },
    {
      "n": 64,
      "resize_count": 6,
      "total_copies": 63,
      "amortised_copies": 0.9844,
      "median_time_us": 16.0,
      "time_per_append_us": 0.25
    },
    {
      "n": 256,
      "resize_count": 8,
      "total_copies": 255,
      "amortised_copies": 0.9961,
      "median_time_us": 44.5,
      "time_per_append_us": 0.1738
    },
    {
      "n": 1024,
      "resize_count": 10,
      "total_copies": 1023,
      "amortised_copies": 0.999,
      "median_time_us": 171.9,
      "time_per_append_us": 0.1679
    }
  ],
  "session4_results.csv": [
    {
      "n": 20,
      "hash_width": 8,
      "candidate_checks": 1,
      "false_positives": 0,
      "confirmed_dupes": 1,
      "naive_checks": 190,
      "naive_dupes": 1,
      "savings_pct": 99.5
    },
    {
      "n": 20,
      "hash_width": 20,
      "candidate_checks": 1,
      "false_positives": 0,
      "confirmed_dupes": 1,
      "naive_checks": 190,
      "naive_dupes": 1,
      "savings_pct": 99.5
    },
    {
      "n": 20,
      "hash_width": 30,
      "candidate_checks": 1,
      "false_positives": 0,
      "confirmed_dupes": 1,
      "naive_checks": 190,
      "naive_dupes": 1,
      "savings_pct": 99.5
    },
    {
      "n": 100,
      "hash_width": 8,
      "candidate_checks": 27,
      "false_positives": 26,
      "confirmed_dupes": 1,
      "naive_checks": 4950,
      "naive_dupes": 1,
      "savings_pct": 99.5
    },
    {
      "n": 100,
      "hash_width": 20,
      "candidate_checks": 1,
      "false_positives": 0,
      "confirmed_dupes": 1,
      "naive_checks": 4950,
      "naive_dupes": 1,
      "savings_pct": 100.0
    },
    {
      "n": 100,
      "hash_width": 30,
      "candidate_checks": 1,
      "false_positives": 0,
      "confirmed_dupes": 1,
      "naive_checks": 4950,
      "naive_dupes": 1,
      "savings_pct": 100.0
    },
    {
      "n": 500,
      "hash_width": 8,
      "candidate_checks": 526,
      "false_positives": 525,
      "confirmed_dupes": 1,
      "naive_checks": 124750,
      "naive_dupes": 1,
      "savings_pct": 99.6
    },
    {
      "n": 500,
      "hash_width": 20,
      "candidate_checks": 1,
      "false_positives": 0,
      "confirmed_dupes": 1,
      "naive_checks": 124750,
      "naive_dupes": 1,
      "savings_pct": 100.0
    },
    {
      "n": 500,
      "hash_width": 30,
      "candidate_checks": 1,
      "false_positives": 0,
      "confirmed_dupes": 1,
      "naive_checks": 124750,
      "naive_dupes": 1,
      "savings_pct": 100.0
    }
  ],
  "session5_results.csv": [
    {
      "n": 1000,
      "baseline_us": 163.4,
      "optimised_us": 87.4,
      "speedup": 1.87,
      "results_match": "True"
    },
    {
      "n": 5000,
      "baseline_us": 1630.4,
      "optimised_us": 690.55,
      "speedup": 2.361,
      "results_match": "True"
    },
    {
      "n": 10000,
      "baseline_us": 3908.05,
      "optimised_us": 1859.9,
      "speedup": 2.101,
      "results_match": "True"
    }
  ],
  "session6_m1_results.csv": [
    {
      "n": 20,
      "scan_us": 4.4,
      "indexed_us": 3.0,
      "batched_3q_us": 4.4,
      "scan_vs_indexed": 1.47,
      "correct": "True"
    },
    {
      "n": 100,
      "scan_us": 22.05,
      "indexed_us": 10.1,
      "batched_3q_us": 10.3,
      "scan_vs_indexed": 2.18,
      "correct": "True"
    },
    {
      "n": 500,
      "scan_us": 78.0,
      "indexed_us": 51.25,
      "batched_3q_us": 61.65,
      "scan_vs_indexed": 1.52,
      "correct": "True"
    },
    {
      "n": 1000,
      "scan_us": 216.35,
      "indexed_us": 121.0,
      "batched_3q_us": 98.25,
      "scan_vs_indexed": 1.79,
      "correct": "True"
    },
    {
      "n": 5000,
      "scan_us": 1482.6,
      "indexed_us": 596.4,
      "batched_3q_us": 599.6,
      "scan_vs_indexed": 2.49,
      "correct": "True"
    },
    {
      "n": 10000,
      "scan_us": 3343.95,
      "indexed_us": 1858.1,
      "batched_3q_us": 2944.4,
      "scan_vs_indexed": 1.8,
      "correct": "True"
    }
  ],
  "session7_results.csv": [
    {
      "n": 100,
      "fw_query_us": 3.321,
      "fw_update_us": 1.458,
      "lst_query_us": 7.707,
      "lst_rangeadd_us": 10.514,
      "naive_query_us": 2.783
    },
    {
      "n": 1000,
      "fw_query_us": 4.14,
      "fw_update_us": 1.635,
      "lst_query_us": 10.841,
      "lst_rangeadd_us": 19.959,
      "naive_query_us": 4.644
    },
    {
      "n": 10000,
      "fw_query_us": 4.011,
      "fw_update_us": 2.133,
      "lst_query_us": 13.049,
      "lst_rangeadd_us": 30.756,
      "naive_query_us": 29.996
    }
  ],
  "session8_results.csv": [
    {
      "n": 10,
      "insert_us_per_op": 6.69,
      "query_us": 0.389,
      "unique_nodes": 33,
      "sharing_ratio": 0.4
    },
    {
      "n": 50,
      "insert_us_per_op": 6.73,
      "query_us": 0.266,
      "unique_nodes": 289,
      "sharing_ratio": 0.773
    },
    {
      "n": 100,
      "insert_us_per_op": 9.817,
      "query_us": 0.392,
      "unique_nodes": 696,
      "sharing_ratio": 0.862
    },
    {
      "n": 500,
      "insert_us_per_op": 28.969,
      "query_us": 0.343,
      "unique_nodes": 5283,
      "sharing_ratio": 0.958
    }
  ],
  "session9_results.csv": [
    {
      "n": 20,
      "combined_chars": 368,
      "build_ms": 0.27,
      "query_us": 13.92,
      "matches_found": 14,
      "matches_oracle": "True"
    },
    {
      "n": 100,
      "combined_chars": 2226,
      "build_ms": 5.41,
      "query_us": 95.69,
      "matches_found": 44,
      "matches_oracle": "True"
    },
    {
      "n": 300,
      "combined_chars": 6942,
      "build_ms": 50.13,
      "query_us": 555.2,
      "matches_found": 109,
      "matches_oracle": "True"
    }
  ]
};
