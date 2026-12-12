from dataclasses import dataclass

from ...domain import Depot
from ..moves import Move, Neighbourhood
from ..moves.tabu_keys import TabuKey
from ..solution import Solution
from ..solution_evaluator import SolutionEvaluator
from .memory import TabuMemory


@dataclass(frozen=True)
class Candidate:
    solution: Solution
    cost: int
    keys_to_register: tuple[TabuKey, ...]


def select_candidate(
    solution: Solution,
    depot: Depot,
    tabu_memory: TabuMemory[TabuKey],
    *,
    iteration: int,
    best_cost: int,
) -> Candidate | None:
    """Select the cheapest admissible neighbor, keeping the first in a tie."""
    best_candidate = None
    for move in Neighbourhood.generate_moves(solution):
        neighbor, cost = _evaluate_neighbor(solution, depot, move)
        if best_candidate is not None and cost >= best_candidate.cost:
            continue

        keys = move.tabu_keys(solution)
        improves_global_best = cost < best_cost
        if not improves_global_best and tabu_memory.is_tabu(
            keys.to_check, iteration=iteration
        ):
            continue

        best_candidate = Candidate(neighbor, cost, keys.to_register)
    return best_candidate


def _evaluate_neighbor(
    solution: Solution, depot: Depot, move: Move
) -> tuple[Solution, int]:
    neighbor = solution.copy()
    move.apply(neighbor)
    cost = SolutionEvaluator.evaluate(neighbor, depot)
    return neighbor, cost
