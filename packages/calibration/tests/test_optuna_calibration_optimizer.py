from optuna.distributions import IntDistribution

from cvrp_calibration.calibration_result import CalibrationResult
from cvrp_calibration.optuna_calibration_optimizer import OptunaCalibrationOptimizer
from cvrp_calibration.optuna_param_sampler import OptunaParamSampler
from cvrp_core.search.tabu import TabuSearchConfig


def test_minimizes_the_gap_and_reproduces_trials_when_reusing_the_optimizer() -> None:
    sampler = OptunaParamSampler(
        max_iterations=IntDistribution(0, 5),
        stagnation_limit=IntDistribution(1, 5),
        tabu_tenure_min=IntDistribution(1, 3),
        tabu_tenure_max=IntDistribution(3, 5),
    )
    optimizer = OptunaCalibrationOptimizer(sampler=sampler)
    n_trials = 8
    seed = -7
    evaluated_trials: list[tuple[TabuSearchConfig, float]] = []

    def evaluate(config: TabuSearchConfig) -> float:
        gap = 0.5 - 0.1 * config.iteration_stop.max_iterations
        evaluated_trials.append((config, gap))
        return gap

    result = optimizer.minimize(evaluate, n_trials=n_trials, seed=seed)
    first_run = evaluated_trials.copy()
    evaluated_trials.clear()
    repeated_result = optimizer.minimize(evaluate, n_trials=n_trials, seed=seed)

    best_config, best_gap = min(first_run, key=lambda trial: trial[1])
    assert len(first_run) == n_trials
    assert best_gap < max(gap for _, gap in first_run)
    assert result == CalibrationResult(best_config=best_config, mean_gap=best_gap)
    assert evaluated_trials == first_run
    assert repeated_result == result
