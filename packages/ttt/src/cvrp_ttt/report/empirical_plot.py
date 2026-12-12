from pathlib import Path

import seaborn as sns
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.font_manager import get_font_names
from matplotlib.ticker import PercentFormatter

from ..experiment_result import ExperimentResult
from ..run_result import RunStatus

_PAPER = "#fbf4e5"
_INK = "#42291b"
_MUTED = "#735342"
_TERRACOTTA = "#a7391b"
_FONT = "Georgia" if "Georgia" in get_font_names() else "DejaVu Serif"


def empirical_points(result: ExperimentResult) -> list[tuple[float, float]]:
    """Return TTT plotting positions following Aiex, Resende and Ribeiro (2007)."""
    times = sorted(run.elapsed_seconds for run in result.runs if run.reached_target)
    # Unsuccessful attempts contribute to n but have no observed hitting time.
    n = len(result.runs)
    return [(time, (rank - 0.5) / n) for rank, time in enumerate(times, start=1)]


def export_plot(result: ExperimentResult, destination: Path) -> None:
    """Export a headless TTT plot in the format selected by the file extension."""
    points = empirical_points(result)
    figure = Figure(figsize=(8, 5), facecolor=_PAPER)
    axes = figure.subplots()
    figure.subplots_adjust(left=0.13, right=0.96, bottom=0.22, top=0.79)
    _label_experiment(figure, result, len(points))
    last_observation = max(run.elapsed_seconds for run in result.runs)
    limit = last_observation or result.config.time_limit_seconds
    _configure_axes(axes, limit)

    if points:
        _draw_curve(axes, points)
        halfway_rank = (len(result.runs) + 1) // 2
        if len(points) >= halfway_rank:
            _mark_hit(axes, halfway_rank, points[halfway_rank - 1], limit)
    else:
        axes.text(
            0.5,
            0.5,
            "Nenhuma execução atingiu o alvo",
            transform=axes.transAxes,
            ha="center",
            va="center",
            family=_FONT,
            color=_MUTED,
            backgroundcolor=_PAPER,
        )

    figure.savefig(destination, dpi=180, bbox_inches="tight", pad_inches=0.2)


def _draw_curve(axes: Axes, points: list[tuple[float, float]]) -> None:
    times, probabilities = zip(*points)
    axes.fill_between(
        times, probabilities, color="#cf5524", alpha=0.20, linewidth=0, gid="ttt-area"
    )
    sns.lineplot(
        ax=axes,
        x=list(times),
        y=list(probabilities),
        estimator=None,
        errorbar=None,
        sort=False,
        color=_TERRACOTTA,
        linewidth=1.9,
        marker="o",
        markersize=3.3,
        markeredgewidth=0,
        clip_on=False,
        gid="ttt-curve",
    )


def _mark_hit(axes: Axes, rank: int, point: tuple[float, float], limit: float) -> None:
    time, probability = point
    axes.plot([0, time, time], [probability, probability, 0], "--", color=_MUTED, lw=1)
    axes.scatter(
        [time], [probability], s=48, color=_TERRACOTTA, clip_on=False, zorder=4
    )
    label_on_right = time <= limit / 2
    seconds = f"{time:.3g}".replace(".", ",")
    axes.annotate(
        f"{rank}º acerto em {seconds} s",
        xy=point,
        xytext=(48, -36) if label_on_right else (-48, 36),
        textcoords="offset points",
        ha="left" if label_on_right else "right",
        family=_FONT,
        color=_INK,
        fontsize=12,
        arrowprops={
            "arrowstyle": "->",
            "color": _INK,
            "connectionstyle": "arc3,rad=-0.17",
        },
    )


def _configure_axes(axes: Axes, limit: float) -> None:
    axes.set_facecolor(_PAPER)
    axes.set_xlim(0, limit)
    axes.set_ylim(0, 1)
    axes.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    axes.set_xlabel("Tempo (s)", labelpad=8, family=_FONT, color=_INK)
    axes.set_ylabel("Probabilidade acumulada", labelpad=10, family=_FONT, color=_INK)
    axes.set_axisbelow(True)
    axes.grid(axis="y", color="#dfd2b9", linewidth=0.75)
    axes.spines[["left", "right", "top"]].set_visible(False)
    axes.spines["bottom"].set_color(_MUTED)
    axes.tick_params(length=0, pad=7, colors=_MUTED)
    for label in axes.get_xticklabels() + axes.get_yticklabels():
        label.set_fontfamily(_FONT)


def _label_experiment(figure: Figure, result: ExperimentResult, hits: int) -> None:
    name = result.instance.name or "Instância sem nome"
    limit = result.config.time_limit_seconds
    timeouts = sum(run.status is RunStatus.TIMEOUT for run in result.runs)
    exhausted = sum(run.status is RunStatus.NO_ADMISSIBLE_MOVE for run in result.runs)
    timeout_label = "timeout" if timeouts == 1 else "timeouts"

    figure.text(
        0.045,
        0.92,
        f"Time-to-Target  ·  {name}",
        fontsize=16,
        weight="bold",
        family=_FONT,
        color=_INK,
        parse_math=False,
    )
    figure.text(
        0.045,
        0.85,
        f"Custo-alvo {result.instance.optimal_cost}    ·    Limite {limit:g} s",
        family=_FONT,
        color=_MUTED,
    )
    figure.text(
        0.045,
        0.035,
        f"{hits}/{len(result.runs)} acertos    ·    "
        f"{timeouts} {timeout_label}    ·    {exhausted} sem movimentos admissíveis",
        family=_FONT,
        color=_MUTED,
    )
