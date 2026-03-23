from dagster import Definitions
from dagster_dbt import DbtCliResource
from .assets import project1_dbt_assets
from .project import project1_project
from .schedules import schedules

defs = Definitions(
    assets=[project1_dbt_assets],
    schedules=schedules,
    resources={
        "dbt": DbtCliResource(project_dir=project1_project),
    },
)