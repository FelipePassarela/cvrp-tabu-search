from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from optuna import create_study
from optuna.samplers import TPESampler
from optuna.trial import Trial

from cvrp_core.search.tabu import TabuSearchConfig

from .calibration_result import CalibrationResult
from .optuna_param_sampler import OptunaParamSampler


@dataclass(frozen=True)
class OptunaCalibrationOptimizer:
    """Run an independent Optuna study for each calibration."""

    sampler: OptunaParamSampler

    def minimize(
        self,
        evaluate: Callable[[TabuSearchConfig], float],
        *,
        n_trials: int,
        seed: int,
    ) -> CalibrationResult:
        # Optuna's sampler takes a 32-bit unsigned seed, unlike the tabu search.
        optuna_seed = seed % (2**32)
        study = create_study(direction="minimize", sampler=TPESampler(seed=optuna_seed))

        objective = partial(self._evaluate_trial, evaluate=evaluate)
        study.optimize(objective, n_trials=n_trials)

        best_config = self.sampler.sample(study.best_trial)
        return CalibrationResult(best_config=best_config, mean_gap=study.best_value)

    def _evaluate_trial(
        self, trial: Trial, *, evaluate: Callable[[TabuSearchConfig], float]
    ) -> float:
        config = self.sampler.sample(trial)
        return evaluate(config)
