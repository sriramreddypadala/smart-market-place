"""Session 1 - Independent correctness oracle.

Deliberately does NOT import linear_search.py. It uses a different style:
all three conditions are evaluated for every record (no short-circuiting) and
the result is sorted. If both implementations agree, a shared bug is unlikely.
"""


def oracle_matching_ids(products, category="Laptop", max_price=60000, stock_greater_than=0):
    result = []
    for p in products:
        conditions = [
            p.category == category,
            p.price <= max_price,
            p.stock > stock_greater_than,
        ]
        if all(conditions):
            result.append(p.product_id)
    return sorted(result)


if __name__ == "__main__":
    from products import FIXTURE_20, EXPECTED_IDS_20
    got = oracle_matching_ids(FIXTURE_20)
    print("Oracle IDs :", got)
    print("Expected   :", EXPECTED_IDS_20)
    print("PASS" if got == EXPECTED_IDS_20 else "FAIL")
