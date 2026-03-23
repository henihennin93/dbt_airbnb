from pathlib import Path

from dagster_dbt import DbtProject

project1_project = DbtProject(
    project_dir=Path(__file__).joinpath("..", "..", "..").resolve(),
    packaged_project_dir=Path(__file__).joinpath("..", "..", "dbt-project").resolve(),
)
project1_project.prepare_if_dev()