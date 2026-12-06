"""Lab 01 detail: what each of the three stacks contains (the same shape for cli, terraform and bicep).

Regenerate (needs Graphviz on PATH and `pip install diagrams`):
    python docs/diagrams/container_apps_stack.py
"""

from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.azure.compute import ContainerApps
from diagrams.azure.containers import ContainerRegistries
from diagrams.azure.databases import AzureDatabasePostgresqlServer
from diagrams.azure.identity import ManagedIdentities
from diagrams.azure.other import WorkerContainerApp
from diagrams.azure.security import KeyVaults
from diagrams.azure.storage import AzureFileshares
from diagrams.onprem.client import Users

OUT = Path(__file__).resolve().parents[1] / "images" / "lab01-stack"

graph = {"fontsize": "22", "pad": "0.5", "nodesep": "0.9", "ranksep": "1.2", "splines": "spline"}
edge = {"fontsize": "13"}
https = {"color": "darkgreen"}
identity_edge = {"style": "dashed", "color": "steelblue"}

with Diagram(
    "One stack (same shape for cli, terraform, bicep)",
    filename=str(OUT),
    outformat="png",
    show=False,
    direction="TB",
    graph_attr=graph,
    edge_attr=edge,
):
    users = Users("Browser")

    with Cluster("Container Apps environment"):
        web = ContainerApps("Web\nBlazor Server")
        api = ContainerApps("Api\nASP.NET Core")
        worker = WorkerContainerApp("Worker\nno ingress")
        migrator = WorkerContainerApp("Migrator\nmanual job")

    with Cluster("Data"):
        files = AzureFileshares("Azure Files\nuploads")
        db = AzureDatabasePostgresqlServer("PostgreSQL 17\nFlexible B1ms")

    with Cluster("Identity and secrets  (no passwords in app config)"):
        identity = ManagedIdentities("User-assigned\nidentity")
        vault = KeyVaults("Key Vault\n(RBAC)")
        acr = ContainerRegistries("Container Registry\n(admin user off)")

    users >> Edge(label="HTTPS", **https) >> web
    users >> Edge(label="CSV upload", **https) >> api
    web >> Edge(label="REST") >> api

    api >> Edge(label="store file") >> files
    files >> Edge(label="read file") >> worker
    api >> db
    worker >> Edge(label="claim job\nSKIP LOCKED") >> db
    migrator >> Edge(label="schema") >> db

    identity >> Edge(label="AcrPull", **identity_edge) >> acr
    identity >> Edge(label="Secrets User", **identity_edge) >> vault
