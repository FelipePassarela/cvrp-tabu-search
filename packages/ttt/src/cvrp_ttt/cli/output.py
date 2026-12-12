from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory

from ..experiment_result import ExperimentResult
from ..report.json_exporter import export_json


class PlotFormat(StrEnum):
    PNG = "png"
    SVG = "svg"
    PDF = "pdf"


@dataclass(frozen=True)
class OutputPaths:
    json: Path
    plot: Path
    overwrite: bool = False


def prepare_output(
    path: Path, directory: Path, plot_format: PlotFormat, *, overwrite: bool = False
) -> OutputPaths:
    """Check both destinations before starting a potentially long experiment."""
    paths = OutputPaths(
        json=directory / f"{path.stem}.json",
        plot=directory / f"{path.stem}.{plot_format.value}",
        overwrite=overwrite,
    )
    directory.mkdir(parents=True, exist_ok=True)

    for destination in (paths.json, paths.plot):
        if destination.is_dir():
            raise IsADirectoryError(f"Expected a file at {destination}.")
        if destination.resolve() == path.resolve():
            raise ValueError(f"Cannot overwrite the input file {path}.")
        if destination.exists() and not overwrite:
            raise FileExistsError(
                f"{destination} already exists. Use --overwrite to replace it."
            )

    return paths


def export_result(result: ExperimentResult, paths: OutputPaths) -> None:
    with _output_file(paths.json, paths.overwrite) as destination:
        export_json(result, destination)

    # Load the plotting stack only after the observations are safely on disk.
    from ..report.empirical_plot import export_plot

    with _output_file(paths.plot, paths.overwrite) as destination:
        export_plot(result, destination)


@contextmanager
def _output_file(destination: Path, overwrite: bool) -> Generator[Path]:
    """Finish rendering before replacing a file or claiming a new destination."""
    with TemporaryDirectory(dir=destination.parent) as directory:
        staged = Path(directory) / destination.name
        yield staged
        if overwrite:
            staged.replace(destination)
            return

        # Another run may have finished since the initial conflict check.
        with staged.open("rb") as source, destination.open("xb") as target:
            copyfileobj(source, target)
