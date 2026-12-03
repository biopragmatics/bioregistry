"""Command line interface for exports."""

import click


@click.command()
@click.option("--jskos", is_flag=True, help="Export only the JSKOS concept scheme.")
@click.pass_context
def export(ctx: click.Context, jskos: bool) -> None:
    """Export as SSSOM, RDF, TSV, and other formats."""
    if jskos:
        from .jskos_export import export_jskos

        export_jskos()
        return

    from .prefix_maps import generate_contexts
    from .rdf_export import export_rdf
    from .sssom_export import export_sssom
    from .tables_export import export_tables
    from .tsv_export import export_tsv
    from .warnings_export import export_warnings
    from .yaml_export import export_yaml

    ctx.invoke(export_warnings)
    ctx.invoke(export_rdf)
    ctx.invoke(export_tsv)
    ctx.invoke(export_yaml)
    ctx.invoke(export_sssom)
    ctx.invoke(export_tables)
    ctx.invoke(generate_contexts)


if __name__ == "__main__":
    export()
