# Azure Labs

![Azure](https://img.shields.io/badge/Microsoft_Azure-PaaS_%2B_AKS-0078D4)
![Terraform](https://img.shields.io/badge/Terraform-1.17-7B42BC?logo=terraform&logoColor=white)
![Bicep](https://img.shields.io/badge/Bicep-0.49-0078D4)
![.NET](https://img.shields.io/badge/.NET-10-512BD4?logo=dotnet&logoColor=white)
![Secrets](https://img.shields.io/badge/secrets_in_repo-none-success)

Hands-on Azure work, kept as code and evidence. Every lab was deployed to a real subscription (or a Microsoft Learn
sandbox), checked end to end, and written down with what broke on the way.

## Labs

| # | Lab | Azure services | Tools | Status |
|---|---|---|---|---|
| 01 | [Container Apps, three ways](labs/01-container-apps-iac/) | Container Apps, PostgreSQL Flexible Server, Key Vault, Container Registry, Azure Files, Managed Identity | az CLI, Terraform, Bicep | ✅ Deployed and verified |
| 02 | App Service + Azure SQL + App Insights | App Service, Azure SQL, Application Insights | Microsoft Learn sandbox | 📋 Planned |
| 03 | Functions + Service Bus | Azure Functions, Service Bus | Core Tools, Service Bus emulator, Azurite | 📋 Planned |
| 04 | CI/CD with Azure DevOps | Azure Pipelines, Boards | Self-hosted agent, Bicep/Terraform | 📋 Planned |
| 05 | [Ledgerline on AKS](labs/05-ledgerline-aks/) | AKS, Container Registry, Load Balancer, public IP with DNS label | Terraform, Helm, Traefik, cert-manager + Let's Encrypt | ✅ Deployed and verified (cluster stopped) |

## Lab 01 at a glance

<img src="docs/images/lab01-overview.png" alt="One app deployed three ways into one Container Apps environment" width="560">

One .NET application (Api, Blazor Web, background Worker, Migrator job) deployed three times: with an imperative
`az` CLI script, with Terraform and with Bicep. Each deployment has its own database, registry, vault, identity and
storage; the three share one Container Apps environment because a Free Trial subscription allows only one.
[Read the lab →](labs/01-container-apps-iac/)

## Lab 05 at a glance

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/lab05-architecture-dark.svg">
  <img src="docs/images/lab05-architecture.svg" alt="Ledgerline on Azure: one HTTPS host on an Azure load balancer in front of Traefik, which routes to the web UI, the gateway and the ledgerline realm of Keycloak in a one-node AKS cluster; images come from Azure Container Registry, all created by Terraform." width="720">
</picture>

A .NET 10 microservices system ([Ledgerline](https://github.com/kubicix/ledgerline): nine services, Keycloak, Kafka,
RabbitMQ, PostgreSQL, MongoDB) on a one-node AKS cluster in Sweden Central, built with Terraform and its existing Helm
chart, served over HTTPS with a Let's Encrypt certificate and checked from the public internet on 2026-12-11: smoke
flow, browser login and transfer, Keycloak exposure probes and a trace across six services.
[Read the lab →](labs/05-ledgerline-aks/)

## Ground rules

- 🔐 **No secrets in git.** Passwords are generated at deploy time and live in Key Vault; apps hold vault references
  and read them as a managed identity. Terraform state, plans, `.tfvars` and `.env` files are ignored.
- 🧾 **Evidence, not claims.** Each lab lists the commands that proved it works, and what was not verified.
- 🧹 **Cheap and disposable.** Smallest SKUs, one command to tear down.

## Layout

```text
labs/<nn>-<name>/   code, README and evidence for one lab
docs/diagrams/      diagram sources (Python "diagrams" package with the official Azure icons)
docs/images/        rendered diagrams (lab 05's SVGs come from the Ledgerline repo)
```

Regenerate the diagrams: install [Graphviz](https://graphviz.org/download/), `pip install diagrams`, then run the
scripts in `docs/diagrams/`.

Icons: Azure service icons ship with the [diagrams](https://diagrams.mingrammer.com/) package; the Bicep logo comes
from [Azure/bicep](https://github.com/Azure/bicep) (MIT) and the Azure logo from
[devicons/devicon](https://github.com/devicons/devicon) (MIT), both in `docs/diagrams/icons/`. Lab 05's diagram uses
Microsoft's [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) under Microsoft's terms
for architecture diagrams; its other logos are credited in [the lab](labs/05-ledgerline-aks/).
