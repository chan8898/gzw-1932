"""Independent reproducible streams, unaffected by hash randomization or build order."""

from hashlib import sha256
from random import Random


def object_seed(object_id: str, global_seed: int) -> int:
    return int.from_bytes(sha256(f"{global_seed}\0{object_id}".encode()).digest()[:8], "big")


def rng_for(object_id: str, global_seed: int) -> Random:
    return Random(object_seed(object_id, global_seed))
