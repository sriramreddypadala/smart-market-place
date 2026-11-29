"""Session 1 - External Memory (block I/O) SIMULATION.

SIMULATED, not measured: records sit in an imaginary disk, B records per block.
We count how many block reads an algorithm would need. No real disk is touched.
"""
import math
from linear_search import OperationCounter, record_matches


class BlockStorage:
    def __init__(self, records, block_size=4):
        if block_size < 1:
            raise ValueError("block_size must be >= 1")
        self.records = records
        self.block_size = block_size
        self.block_reads = 0

    @property
    def num_blocks(self):
        return math.ceil(len(self.records) / self.block_size)

    def read_block(self, block_index):
        """One 'I/O': returns the B records of that block (last block may be shorter)."""
        self.block_reads += 1
        start = block_index * self.block_size
        return self.records[start:start + self.block_size]


def block_scan(products, block_size=4, category="Laptop", max_price=60000, stock_greater_than=0):
    """Scan block by block. Returns (matching_ids, block_reads)."""
    storage = BlockStorage(products, block_size)
    counter = OperationCounter()
    ids = []
    for b in range(storage.num_blocks):
        for p in storage.read_block(b):
            if record_matches(p, category, max_price, stock_greater_than, counter):
                ids.append(p.product_id)
    return ids, storage.block_reads


def theoretical_scan_blocks(n, block_size):
    """Theory: a full scan costs ceil(n / B) block reads."""
    return math.ceil(n / block_size)


def blocks_for_positions(positions, block_size):
    """Fetching records at given array positions one by one (each fetch = 1 block read
    unless the block is already cached). Returns (reads_without_cache, distinct_blocks)."""
    return len(positions), len({pos // block_size for pos in positions})


if __name__ == "__main__":
    from products import FIXTURE_20
    ids, reads = block_scan(FIXTURE_20, 4)
    print("IDs:", ids, "| block reads:", reads, "| theory:", theoretical_scan_blocks(20, 4))
