"""Session 1 tests. Run:  python test_session1.py   (prints PASS/FAIL per test)."""
import sys
from products import Product, FIXTURE_20, EXPECTED_IDS_20, get_dataset, generate_products
from linear_search import linear_search
from correctness_oracle import oracle_matching_ids
from block_simulation import block_scan, theoretical_scan_blocks, BlockStorage, blocks_for_positions

RESULTS = []


def check(name, condition):
    RESULTS.append(condition)
    print(f"[{'PASS' if condition else 'FAIL'}] {name}")


def mk(pid, cat="Laptop", price=50000, stock=5):
    return Product(pid, f"t{pid}", "d", cat, price, stock, 1)


def run():
    # ---- normal inputs ----
    ids, ops = linear_search(FIXTURE_20)
    check("Fixture: linear search == expected IDs from brief", ids == EXPECTED_IDS_20)
    check("Fixture: oracle == expected IDs from brief", oracle_matching_ids(FIXTURE_20) == EXPECTED_IDS_20)
    check("Fixture has exactly 20 unique IDs", len({p.product_id for p in FIXTURE_20}) == 20)
    check("Operation count: 20 records examined", ops.records_examined == 20)
    check("Operation count: category comparisons == n", ops.category_comparisons == 20)

    for n in (20, 100, 1000):
        d = get_dataset(n)
        check(f"n={n}: linear search == oracle", linear_search(d)[0] == oracle_matching_ids(d))
        check(f"n={n}: block scan == oracle", block_scan(d, 4)[0] == oracle_matching_ids(d))
    check("Generator is reproducible (same seed)", generate_products(100) == generate_products(100))

    # ---- edge cases ----
    check("Empty catalogue -> no matches", linear_search([])[0] == [] and oracle_matching_ids([]) == [])
    check("Boundary: price == 60000 matches", linear_search([mk(1, price=60000)])[0] == [1])
    check("Boundary: price == 60001 rejected", linear_search([mk(1, price=60001)])[0] == [])
    check("Boundary: stock == 0 rejected", linear_search([mk(1, stock=0)])[0] == [])
    check("Boundary: stock == 1 accepted", linear_search([mk(1, stock=1)])[0] == [1])
    check("Category is exact-match (case-sensitive)", linear_search([mk(1, cat="laptop")])[0] == [])
    check("'Laptop Bag' is not 'Laptop'", linear_search([mk(1, cat="Laptop Bag")])[0] == [])
    allm = [mk(i) for i in range(1, 6)]
    check("All records match", linear_search(allm)[0] == [1, 2, 3, 4, 5])
    nonem = [mk(i, cat="Tablet") for i in range(1, 6)]
    check("No records match", linear_search(nonem)[0] == [])
    check("Short-circuit: non-Laptop costs 1 comparison each",
          linear_search(nonem)[1].total_comparisons == 5)

    # ---- block simulation ----
    ids, reads = block_scan(FIXTURE_20, 4)
    check("Block scan n=20,B=4 reads 5 blocks", reads == 5 == theoretical_scan_blocks(20, 4))
    check("Block scan n=21,B=4 reads 6 blocks (partial last block)",
          block_scan([mk(i) for i in range(1, 22)], 4)[1] == 6)
    check("Block scan n=0 reads 0 blocks", block_scan([], 4)[1] == 0)
    check("Block scan n=1 reads 1 block", block_scan([mk(1)], 4)[1] == 1)
    check("Block scan n=1000,B=4 reads 250", block_scan(get_dataset(1000), 4)[1] == 250)
    check("Last block holds remainder records", len(BlockStorage(list(range(10)), 4).read_block(2)) == 2)
    try:
        BlockStorage([], 0)
        check("block_size=0 raises ValueError", False)
    except ValueError:
        check("block_size=0 raises ValueError", True)
    pos = [i - 1 for i in EXPECTED_IDS_20]
    check("Scattered fetch of 10 matches touches 5 distinct blocks (all of them)",
          blocks_for_positions(pos, 4) == (10, 5))

    passed = sum(RESULTS)
    print(f"\n{passed}/{len(RESULTS)} tests passed")
    print("OVERALL: PASS" if passed == len(RESULTS) else "OVERALL: FAIL")
    return passed == len(RESULTS)


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
