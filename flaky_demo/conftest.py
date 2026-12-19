import os
import random


def pytest_collection_modifyitems(items):
    """Shuffle the test order only when SHUFFLE_SEED is set (demo only)."""
    seed = os.environ.get("SHUFFLE_SEED")
    if seed is not None:
        random.Random(int(seed)).shuffle(items)