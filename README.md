# Azure Labs

![Azure](https://img.shields.io/badge/Microsoft_Azure-PaaS-0078D4)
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

## Lab 01 at a glance

<img src="docs/images/lab01-overview.png" alt="One app deployed three ways into one Container Apps environment" width="560">

One .NET application (Api, Blazor Web, background Worker, Migrator job) deployed three times: with an imperative
`az` CLI script, with Terraform and with Bicep. Each deployment has its own database, registry, vault, identity and
storage; the three share one Container Apps environment because a Free Trial subscription allows only one.
[Read the lab →](labs/01-container-apps-iac/)

## Ground rules

- 🔐 **No secrets in git.** Passwords are generated at deploy time and live in Key Vault; apps hold vault references
  and read them as a managed identity. Terraform state, plans, `.tfvars` and `.env` files are ignored.
- 🧾 **Evidence, not claims.** Each lab lists the commands that proved it works, and what was not verified.
- 🧹 **Cheap and disposable.** Smallest SKUs, one command to tear down.

## Layout

```text
labs/<nn>-<name>/   code, README and evidence for one lab
docs/diagrams/      diagram sources (Python "diagrams" package with the official Azure icons)
docs/images/        rendered diagrams
```

Regenerate the diagrams: install [Graphviz](https://graphviz.org/download/), `pip install diagrams`, then run the
scripts in `docs/diagrams/`.

Icons: Azure service icons ship with the [diagrams](https://diagrams.mingrammer.com/) package; the Bicep logo comes
from [Azure/bicep](https://github.com/Azure/bicep) (MIT) and the Azure logo from
[devicons/devicon](https://github.com/devicons/devicon) (MIT), both in `docs/diagrams/icons/`.
