from dagster import AssetExecutionContext
from dagster_dbt import DbtCliResource, dbt_assets

from .project import project1_project


@dbt_assets(manifest=project1_project.manifest_path)
def project1_dbt_assets(context: AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()
    