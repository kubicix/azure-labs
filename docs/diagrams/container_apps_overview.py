"""Lab 01 overview: one app, deployed three ways into one shared Container Apps environment.

Regenerate (needs Graphviz on PATH and `pip install diagrams`):
    python docs/diagrams/container_apps_overview.py
"""

from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.azure.compute import ContainerApps
from diagrams.azure.general import Powershell, Templates
from diagrams.azure.other import ContainerAppsEnvironments
from diagrams.onprem.iac import Terraform

OUT = Path(__file__).resolve().parents[1] / "images" / "lab01-overview"

graph = {"fontsize": "22", "pad": "0.5", "nodesep": "1.2", "ranksep": "1.0", "splines": "spline"}
edge = {"fontsize": "13"}

with Diagram(
    "One app, three ways to deploy it",
    filename=str(OUT),
    outformat="png",
    show=False,
    direction="TB",
    graph_attr=graph,
    edge_attr=edge,
):
    cli = Powershell("az CLI\n(imperative script)")
    tf = Terraform("Terraform\n(azurerm + azapi)")
    bicep = Templates("Bicep\n(compiles to ARM JSON)")

    with Cluster("Shared Container Apps environment  -  North Europe  (Free Trial allows one)"):
        with Cluster("rg-customerimport-demo"):
            cli_apps = ContainerApps("api / web / worker\n+ migrator job")
        with Cluster("rg-custimp-terraform"):
            tf_apps = ContainerApps("api / web / worker\n+ migrator job")
        with Cluster("rg-custimp-bicep"):
            bcp_apps = ContainerApps("api / web / worker\n+ migrator job")
        env = ContainerAppsEnvironments("cae-custimp")

    cli >> cli_apps
    tf >> tf_apps
    bicep >> bcp_apps
    for apps in (cli_apps, tf_apps, bcp_apps):
        apps - Edge(style="dotted", color="gray") - env
