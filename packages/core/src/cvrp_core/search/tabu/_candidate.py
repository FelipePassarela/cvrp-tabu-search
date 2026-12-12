from dataclasses import dataclass

from ..moves.tabu_keys import TabuKey
from ..solution import Solution


@dataclass(frozen=True)
class Candidate:
    solution: Solution
    cost: int
    keys_to_register: tuple[TabuKey, ...]
