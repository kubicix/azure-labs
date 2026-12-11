# Lab 01 · Container Apps, three ways

![az CLI](https://img.shields.io/badge/az_CLI-2.94-0078D4)
![Terraform](https://img.shields.io/badge/Terraform-azurerm_4_%2B_azapi_2-7B42BC?logo=terraform&logoColor=white)
![Bicep](https://img.shields.io/badge/Bicep-0.49-0078D4)
![Result](https://img.shields.io/badge/end--to--end-passed-success)

The same four-container application deployed with three tools, side by side, into one subscription.

The application is a private .NET 10 project (a CSV customer import system): an **Api** (ASP.NET Core), a **Web**
UI (Blazor Server), a **Worker** that processes uploaded files in the background, and a **Migrator** that applies the
database schema. Its source is not in this repo; the deployments build the images from a local checkout
(`-AppRepo` / `app_repo_path`).

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/images/lab01-stack-dark.svg">
  <img src="../../docs/images/lab01-stack.svg" alt="One stack: Container Apps, PostgreSQL, Azure Files, Key Vault, Container Registry, managed identity" width="860">
</picture>

| Concern | Choice |
|---|---|
| 🧱 Compute | Azure Container Apps; Api and Web with public HTTPS ingress, Worker without ingress, Migrator as a manual job |
| 🐘 Database | Azure Database for PostgreSQL Flexible Server 17, Burstable B1ms |
| 📁 Shared files | Azure Files share mounted at `/data/uploads` in the Api and the Worker |
| 🔑 Secrets | Key Vault (RBAC); apps store a vault reference, not the value |
| 🪪 Identity | One user-assigned managed identity: `AcrPull` on the registry, `Key Vault Secrets User` on the vault |
| 📦 Images | Container Registry (Basic, admin user off), built locally and pushed |

## Three ways

| | [`cli/`](cli/) | [`terraform/`](terraform/) | [`bicep/`](bicep/) |
|---|---|---|---|
| Style | Imperative steps | Declarative, own state | Declarative, Azure is the state |
| Run | `cli\deploy.ps1 -AppRepo <path>` | `terraform apply` | `bicep\deploy.ps1 -AppRepo <path>` |
| Image build + Migrator | In the script | `terraform_data` + `local-exec` | Script between three incremental passes |
| Secrets written by | Bicep module | `azapi` (ARM API, no data-plane role needed) | `@secure()` params into the same module |
| Preview | — | `terraform plan` | `az deployment group what-if` |
| Teardown | Delete the resource group | `terraform destroy` | Delete the resource group |

Shared helpers: [`scripts/push-images.ps1`](scripts/push-images.ps1) and
[`scripts/run-migrator.ps1`](scripts/run-migrator.ps1). The Key Vault module
[`bicep/modules/keyvault.bicep`](bicep/modules/keyvault.bicep) is used by both the CLI script and `main.bicep`.

### Run it

```powershell
# Prerequisites: az login, Docker running, Terraform 1.9+
# Terraform
cd terraform
$env:ARM_SUBSCRIPTION_ID = az account show --query id -o tsv
terraform init
terraform plan -var "app_repo_path=C:\src\app" -var "image_tag=<commit>" -out tfplan
terraform apply tfplan

# Bicep
powershell -File bicep\deploy.ps1 -AppRepo C:\src\app
```

The Terraform and Bicep stacks expect the environment `cae-custimp` from the CLI stack (see below). Teardown order:
Terraform, then Bicep (plus `az containerapp env storage remove ... --storage-name uploads-bicep`), then the CLI stack.

## Results (2026-12-06)

| Check | az CLI | Terraform | Bicep |
|---|---|---|---|
| Apps `Running`, Migrator `Succeeded` | ✅ | ✅ | ✅ |
| Api `/health/ready` 200 | ✅ | ✅ | ✅ |
| CORS preflight allows its own Web origin | ✅ | ✅ | ✅ |
| 10,000-row CSV import: 9,500 ok / 300 invalid / 200 duplicate | ✅ | ✅ | ✅ |
| Re-plan after apply shows no drift | — | ✅ `No changes` | ⚪ not checked |

Every stack has its own database: both new stacks numbered their first import `IMP-20261206-000001`.
Full resource list: [resources.md](resources.md).

Not verified: signing in through the Web UI of the Terraform and Bicep stacks; a second Bicep run or `what-if`.

## What broke, and what I learned

| ⚠️ Problem | Cause | Fix |
|---|---|---|
| App Service plan: `Current Limit (B1 App Service instances): 0`; quota request → `ResourceNotAvailableForOffer` | Free Trial subscriptions get no App Service quota in any region, not even F1 | Container Apps for everything; App Service moves to a Learn sandbox (lab 02) |
| `MaxNumberOfGlobalEnvironmentsInSubExceeded` | Free Trial allows **one** Container Apps environment per subscription, not per region | Terraform and Bicep read the existing environment (`data` / `existing`) and add only their own file-share entry |
| PostgreSQL in Sweden Central: `RegionalAllocationFailed` | No B1ms capacity in that region at the time | Same region as the environment (North Europe) |
| Random `404 ResourceNotFound` on resources that existed | Resource group deleted and re-created under the same name within minutes | New resource group name; never reuse a name right after deleting it |
| First `terraform plan` after apply: 4 changes | Workload-profile environment sets `workload_profile_name = "Consumption"` on every app | Set it explicitly in code |
| Terraform `import` failed with `C:/Program Files/Git/subscriptions/...` | Git Bash rewrites arguments that start with `/` | `MSYS_NO_PATHCONV=1` |

## Security notes

- No secret is in this repo, in the Bicep deployment history (`@secure()`), or in app settings (vault references).
- Terraform keeps generated passwords in its local state, which is git-ignored; a team setup would use a locked
  remote backend in Azure Storage.
- Known shortcuts for a demo: password auth to PostgreSQL, firewall rule `0.0.0.0` (Azure services), file share
  mounted with the account key, one identity for pull and secrets.
