# Session 1 - Computational Models and Project Baseline

## How to run (from inside this folder)
```
python test_session1.py       # 30 tests, prints PASS/FAIL
python experiment.py          # 20 / 100 / 1000 products, writes ../../benchmarks/session1_results.csv
python linear_search.py       # quick demo (also: correctness_oracle.py, block_simulation.py, products.py)
```

## Files
| File | Role |
|---|---|
| `products.py` | `Product` record, fixed 20-product fixture, seeded generator for 100 / 1,000 |
| `linear_search.py` | Linear search with operation counter |
| `correctness_oracle.py` | Independent reference implementation (does not import `linear_search.py`) |
| `block_simulation.py` | External-memory block-read simulation, B = 4 |
| `experiment.py` | Runs all three sizes, compares to oracle, saves CSV |
| `test_session1.py` | Normal + edge-case tests |

## Query
`category == "Laptop"` AND `price <= 60000` AND `stock > 0`.

## About the fixture (please read)
The brief gave the expected IDs (1, 4, 5, 9, 11, 12, 14, 15, 19, 20) but not the 20 records themselves,
so **I designed the fixture to produce exactly that answer**. It includes boundary traps:
ID 5 (price = 60000, matches), ID 10 (price = 60001, rejected), IDs 7 and 18 (Laptop, stock 0), IDs 3 and 17 (too expensive),
and cheap in-stock non-laptops. If your course supplies an official fixture, replace `FIXTURE_20` in `products.py` and re-run the tests.
The 100- and 1,000-product datasets are synthetic (`random.Random(42)`), so they are reproducible.

## Algorithm: Linear Search
```
for each product p in catalogue:        # n iterations
    if p.category != "Laptop": skip     # 1 comparison
    elif p.price > 60000: skip          # +1 comparison
    elif p.stock > 0: keep p            # +1 comparison
```
Conditions short-circuit, so the number of comparisons per record is 1 to 3.
- **Time:** O(n) - every record is examined, no matter how many match. Best = worst = Theta(n) for a full filter query.
- **Extra space:** O(k) for k matching IDs.
- **Why exactness matters:** `<=` vs `<` and `> 0` vs `>= 0` are classic off-by-one bugs; the fixture traps them.

## Correctness oracle
The oracle evaluates all three conditions for every record with `all([...])` and sorts the result - a deliberately different
style from the short-circuit loop. Tests check three-way agreement on the fixture: linear search, oracle, and the expected list from the brief.
On 100 and 1,000 products they check linear search == oracle == block scan.

## Models of computation (theory)
**RAM model.** One processor, unlimited memory, any memory cell accessed in O(1), each basic operation costs 1.
Algorithm cost = number of operations. Our "operation counts" live here. Weakness: ignores that memory has a hierarchy, so it can't explain why scanning sequentially beats jumping around.

**External Memory (I/O) model.** Two levels: small fast memory of size M and a big slow disk; data moves in blocks of B records.
Cost = number of block transfers. Scanning n records costs ceil(n/B) I/Os; fetching n scattered records can cost up to n I/Os.
Our block simulation uses B = 4.

**Cache-oblivious model.** Same two-level cost idea as external memory, but the algorithm does **not** know M or B.
If it is I/O-efficient for *any* B and M (e.g. a plain sequential scan, O(n/B) transfers), it is efficient at every level of the real memory hierarchy at once.
A linear scan is naturally cache-oblivious.

**PRAM (Parallel RAM).** Many processors share one memory and run in lock-step; variants (EREW, CREW, CRCW) differ in how simultaneous reads/writes are handled.
Ignores communication/synchronisation cost, so it is an idealised upper bound on parallel speed-up.

**Work and Span.** *Work* T1 = total operations if run on one processor. *Span* T-infinity = longest chain of dependent operations (critical path).
Parallelism = Work / Span. Filtering is embarrassingly parallel: Work = O(n), and with a parallel reduction/compaction Span = O(log n)
(each record's check is independent). Brent/greedy bound: Tp <= T1/p + T-infinity.
This is **theory only** - the code here is sequential.

## External memory simulation (SIMULATED)
Records are split into blocks of B = 4. Reading a block counts as one I/O.
| n | B | blocks read (simulated) | ceil(n/B) (theory) |
|---|---|---|---|
| 20 | 4 | 5 | 5 |
| 100 | 4 | 25 | 25 |
| 1,000 | 4 | 250 | 250 |

Observation: in the fixture the 10 matches are spread over all 5 blocks, so even indexing directly to just the matches touches every block -
a useful reminder that selectivity does not reduce I/O without an index.

## Experimental results
Produced by `experiment.py` in my sandbox (Python 3.12.3, Linux, 1 vCPU Intel Xeon 2.10 GHz, median of 200 trials).
**Timings are MEASURED but machine-specific - re-run on your computer and use your own numbers in your report.**

| n | matches | records examined (COUNTED) | comparisons (COUNTED) | block reads (SIMULATED) | median time, us (MEASURED) |
|---|---|---|---|---|---|
| 20 | 10 | 20 | 47 | 5 | 3.71 |
| 100 | 22 | 100 | 171 | 25 | 14.08 |
| 1,000 | 164 | 1,000 | 1,563 | 250 | 144.53 |

Reading: records examined and block reads grow exactly linearly (COUNTED/SIMULATED, deterministic). Measured time grows roughly 10x per 10x data, consistent with O(n).
Comparisons are not exactly n x constant because they depend on how many records pass each filter. No memory profiling was done in Session 1.

## Screenshots to take for your report
1. Terminal after `python test_session1.py` showing all PASS and `30/30 tests passed`.
2. Terminal after `python experiment.py` showing the results table and your Python version/platform line.
3. The `FIXTURE_20` list in `products.py` with the boundary-trap comment.
4. `benchmarks/session1_results.csv` opened in VS Code.

## Viva questions
1. **Why is linear search O(n) even when few products match?** It cannot know a record fails without looking at it; every record is examined once.
2. **Why a separate oracle?** If the same code checked itself, a shared logic bug would go unnoticed. The oracle is written independently and in a different style.
3. **What does ID 5 test?** The inclusive boundary `price <= 60000`. ID 10 (60001) tests the other side.
4. **RAM vs External Memory?** RAM counts operations at O(1) per access; EM counts block transfers because disk/memory-hierarchy access cost dominates.
5. **How many I/Os does a scan of 1,000 records need with B = 4?** ceil(1000/4) = 250.
6. **Is your block simulation real disk measurement?** No. It is a counting model; no hardware I/O is measured.
7. **What makes an algorithm cache-oblivious?** It is I/O-efficient without being told B or M; a sequential scan qualifies.
8. **Work vs span for filtering?** Work O(n); span O(log n) with parallel compaction, since checks are independent.
9. **Why did comparison counts differ from n?** Short-circuit evaluation: records failing the category test cost only 1 comparison.
10. **Why is the 20-record fixture's data synthetic?** The brief specified only the expected IDs; I built a fixture that satisfies them and exercises edge cases.

## Limitations
- Fixture is self-designed (see above).
- No graph generated (would need matplotlib, an extra package; the CSV can be charted in Excel). Say if you want one.
- Timing includes Python interpreter overhead and was measured on a shared sandbox, not your hardware.
- Block simulation is a model, not a hardware measurement.
