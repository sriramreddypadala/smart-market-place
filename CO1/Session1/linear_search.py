"""Session 1 - Linear search with operation counting (RAM-model view)."""
from dataclasses import dataclass


@dataclass
class OperationCounter:
    records_examined: int = 0
    category_comparisons: int = 0
    price_comparisons: int = 0
    stock_comparisons: int = 0

    @property
    def total_comparisons(self):
        return self.category_comparisons + self.price_comparisons + self.stock_comparisons


def record_matches(p, category, max_price, stock_greater_than, counter):
    """Check one record. Short-circuits: later fields are only compared if earlier ones pass."""
    counter.records_examined += 1
    counter.category_comparisons += 1
    if p.category != category:
        return False
    counter.price_comparisons += 1
    if p.price > max_price:
        return False
    counter.stock_comparisons += 1
    return p.stock > stock_greater_than


def linear_search(products, category="Laptop", max_price=60000, stock_greater_than=0):
    """Scan every record once. Returns (list_of_matching_ids, OperationCounter). Time: O(n)."""
    counter = OperationCounter()
    ids = []
    for p in products:
        if record_matches(p, category, max_price, stock_greater_than, counter):
            ids.append(p.product_id)
    return ids, counter


if __name__ == "__main__":
    from products import FIXTURE_20
    ids, ops = linear_search(FIXTURE_20)
    print("Matching IDs:", ids)
    print("Operations  :", ops, "| total comparisons =", ops.total_comparisons)
