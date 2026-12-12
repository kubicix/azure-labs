# Lab 06 · App Service with Terraform

![App Service](https://img.shields.io/badge/App_Service-Linux_B2-0078D4)
![Terraform](https://img.shields.io/badge/Terraform-azurerm_4_%2B_azapi_2-7B42BC?logo=terraform&logoColor=white)
![ACR Tasks](https://img.shields.io/badge/images-az_acr_build-0078D4)
![Result](https://img.shields.io/badge/end--to--end-passed-success)

Lab 01's application deployed a fourth time, now on **Azure App Service** instead of Container Apps, with one
`terraform apply` and no Docker on the deploying machine.

The application is [customer-import-pipeline](https://github.com/kubicix/customer-import-pipeline): an **Api**
(ASP.NET Core), a **Web** UI (Blazor Server), a **Worker** that imports uploaded CSV files in the background, and a
**Migrator** that applies the database schema. The deployment builds the images from a local checkout
(`app_repo_path`).

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/images/lab06-architecture-dark.svg">
  <img src="../../docs/images/lab06-architecture.svg" alt="Api, Web and Worker on one App Service plan in Sweden Central; PostgreSQL, Azure Files, Key Vault, Container Registry and the Migrator in Container Instances in UK South; images and secrets reached through one managed identity" width="860">
</picture>

| Concern | Choice |
|---|---|
| 🧱 Compute | One Linux App Service plan (`B2`: 2 vCPU, 3.5 GB) with three container web apps, Always On |
| 🛠️ One-off job | Migrator in Azure Container Instances, `restart_policy = Never`; Terraform waits for `Succeeded` |
| 🐘 Database | Azure Database for PostgreSQL Flexible Server 17, Burstable B1ms |
| 📁 Shared files | Azure Files share mounted at `/data/uploads` in the Api and the Worker |
| 🔑 Secrets | Key Vault (RBAC); app settings hold `@Microsoft.KeyVault(SecretUri=...)` references, not values |
| 🪪 Identity | One user-assigned managed identity: `AcrPull` on the registry, `Key Vault Secrets User` on the vault |
| 📦 Images | Container Registry (Basic, admin user off); built inside the registry with `az acr build --platform linux/amd64` |
| 📍 Regions | Apps in `swedencentral`, everything else in `uksouth` (see below) |

## How one apply runs

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/images/lab06-deploy-steps-dark.svg">
  <img src="../../docs/images/lab06-deploy-steps.svg" alt="One terraform apply in four steps: infrastructure, image builds in the registry, the Migrator in Container Instances, then the three App Service apps" width="860">
</picture>

1. **Infrastructure:** database, registry, vault and its four secrets (written with `azapi` through Resource
   Manager, so no data-plane role is needed), storage and share, identity and both role assignments.
2. **Images:** `terraform_data` + `local-exec` runs four `az acr build` commands. The build happens in Azure on
   x64, so an ARM Mac works, and the command is a plain `az ... && az ...` line that runs under `/bin/sh` and
   Windows `cmd` alike.
3. **Migrator:** a Container Instances group; `az resource wait` blocks until its state is `Succeeded` (exit code 0).
   A failed run times the wait out and stops the apply before any app exists.
4. **Apps:** Worker and Api after the Migrator, Web after the images.

### Run it

```bash
# Prerequisites: az login, Terraform 1.9+, a checkout of kubicix/customer-import-pipeline. No Docker.
cd terraform
export ARM_SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
terraform init
terraform plan -var "app_repo_path=$HOME/src/customer-import-pipeline" -var "image_tag=<commit>" -out tfplan
terraform apply tfplan
terraform output web_url
terraform output -raw seed_admin_password     # generated, kept only in the local state
```

Teardown: `terraform destroy` with the same variables. The stack shares nothing with lab 01.

## What changed in the application

| Change | Why |
|---|---|
| The Worker starts as a web host and answers `GET /health/live` | App Service restarts a container that answers nothing on its port; the Worker had no HTTP listener. Job loop and shutdown timeout unchanged |
| `infra/` added to `.dockerignore` | `az acr build` uploads the build context; it was sending the 641 MB `.terraform/` provider folder with every image |
| Two transitive packages pinned to 10.0.16 | CVE-2026-128145 and CVE-2026-136568 (2026-12-10) failed the NuGet audit, and the build treats warnings as errors |

## Results (2026-12-12)

| Check | Result |
|---|---|
| Four images built in the registry (`az acr task list-runs`) | ✅ api, worker, migrator, web `Succeeded` |
| Migrator container | ✅ exit code 0, schema and two demo users created |
| Three web apps `Running` | ✅ |
| Api `/health/ready` (PostgreSQL and the file share) | ✅ 200 |
| Worker `/health/live`, Web `/health/live` and `/` | ✅ 200 |
| App settings hold vault references; registry password `None` | ✅ |
| CORS preflight allows the Web origin | ✅ |
| 10,000-row CSV import: 9,500 ok / 300 invalid / 200 duplicate | ✅ same as lab 01 |
| Re-plan after apply | ✅ `No changes` |

The import took 14.4 s here and 1.87 s on lab 01's single-region Container Apps stack. Most of the gap is likely the
cross-region database (the Worker makes a few round trips per 5,000-row batch); that was not measured separately.

Full resource list: [resources.md](resources.md).

Not verified: signing in through the Web UI in a browser; the Worker's own log lines (container log collection was
not turned on).

## What broke, and what I learned

| ⚠️ Problem | Cause | Fix |
|---|---|---|
| App Service plan: limit 0 in every region | Free Trial subscriptions get no App Service quota (lab 01) | Upgraded to Pay-As-You-Go; a budget with e-mail alerts at 25/50/75/95/100 % watches the credit |
| PostgreSQL in Sweden Central: `RegionalAllocationFailed` | No B1ms capacity, the same as in lab 01 | Database moved to another region |
| West Europe: every resource `RequestDisallowedByAzure`, "not accepting new customers" | Region closed to new subscriptions (lab 05 hit it too) | Skip the region |
| UK South: `Current Limit (B2 App Service instances): 0` for B1, B2, S1, P0v3 and P1v3 | The Quota API reports 30 there, App Service enforces 0; a limit request fails with `QuotaReductionNotSupported` | `app_location` variable: plan and apps in Sweden Central, data side in UK South |
| First image build ran for minutes before it started | `.dockerignore` did not exclude `infra/`, so the 641 MB provider folder was uploaded | Exclude `infra/` |
| `creating Share: ParentResourceNotFound` | Share requested right after its storage account was created | Transient; the next apply created it |
| `populating Resource Provider cache: unexpected end of JSON input` | Transient Resource Manager error during `plan` | Run again |
| The Worker would be restarted by App Service | No HTTP listener, so the container start check never succeeds | Health endpoint in the Worker |

## Security notes

- No secret is in this repo. Passwords come from `random_password`, live in Key Vault and in the git-ignored local
  Terraform state; the apps read vault references as the managed identity.
- The Migrator gets its values as Container Instances `secure_environment_variables`, which Azure does not return.
- Known shortcuts for a demo: password auth and a `0.0.0.0` (Azure services) firewall rule on PostgreSQL, the share
  mounted with the account key, one identity for pull and secrets, apps and database in different regions over
  public endpoints with TLS. Production would keep them in one region behind VNet integration and private endpoints.
