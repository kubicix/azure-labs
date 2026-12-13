# Lab 07 · Environments on App Service (design note)

![Type](https://img.shields.io/badge/type-design_note-lightgrey)
![Deployed](https://img.shields.io/badge/deployed-nothing-lightgrey)
![Stack](https://img.shields.io/badge/Next.js_%2B_.NET-App_Service-0078D4)

How I would lay out a Next.js web app and a .NET API on Azure App Service across dev, test and prod: where each
environment lives, how config and secrets reach the apps, and how one build is promoted to production through a
staging slot.

**Nothing in this lab was deployed.** Every command, pipeline and Terraform snippet below is illustrative and was not
run. "nordlys" is an invented example name.

## Contents

- [Resource hierarchy](#resource-hierarchy)
- [Environment matrix](#environment-matrix)
- [Naming convention](#naming-convention)
- [Config and secrets](#config-and-secrets)
- [Next.js on App Service](#nextjs-on-app-service)
- [Release flow](#release-flow)
- [Pipeline sketch](#pipeline-sketch-illustrative-not-run)
- [Terraform layout sketch](#terraform-layout-sketch-illustrative-not-run)
- [What I'd verify if this were deployed](#what-id-verify-if-this-were-deployed)

## Resource hierarchy

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/images/lab07-resource-hierarchy-dark.png">
  <img src="../../docs/images/lab07-resource-hierarchy.png" alt="Microsoft Entra tenant containing the tenant root management group; under it mg-nonprod holds sub-nordlys-nonprod with rg-nordlys-dev and rg-nordlys-test, and mg-prod holds sub-nordlys-prod with rg-nordlys-prod, which has a Standard+ plan, a staging slot, PostgreSQL with HA, a key vault and Application Insights; one Azure DevOps pipeline deploys to all of them" width="860">
</picture>

Source: [`docs/diagrams/lab07-resource-hierarchy.html`](../../docs/diagrams/lab07-resource-hierarchy.html).

| Level | What it is | Boundary for |
|---|---|---|
| 1. Tenant (Microsoft Entra ID) | The directory: users, groups, service principals, managed identities | Identity. Every subscription trusts exactly one tenant |
| 2. Management groups | A tree of folders above subscriptions, starting at the tenant root group | Governance. Azure Policy and RBAC assigned here are inherited by everything below |
| 3. Subscriptions | The unit Azure bills and sets quotas on | Billing, quota and access. Prod gets its own subscription |
| 4. Resource groups | A container for resources that live and die together | Lifecycle. Groups do not nest, and each resource sits in exactly one group |
| 5. Resources | Plans and apps, databases, vaults, monitoring | The workload itself |

**Why prod gets its own subscription:**

| Reason | What it buys |
|---|---|
| RBAC isolation | A developer who is Contributor on the non-prod subscription has no role on prod unless granted one there |
| Cost reporting | The bill splits by subscription, so prod spend is visible without relying on tags |
| Quota and blast radius | Quotas are per subscription, so a runaway test cannot use up prod's limits, and a bad change or policy in non-prod stays there |

Stricter policy (for example, requiring private endpoints) is assigned once at `mg-prod` and inherited.

**A deployment slot is not an environment.** The staging slot is part of the prod app: same plan, same subscription,
there so a release can be warmed up and swapped in. Dev and test are separate apps in separate resource groups. Slots
need a Standard or higher plan, which is why only prod is `Standard+`.

```bash
# Illustrative only, not run. Ids are placeholders.
az account management-group create --name mg-nonprod
az account management-group create --name mg-prod
az account management-group subscription add --name mg-nonprod --subscription <nonprod-subscription-id>
az account management-group subscription add --name mg-prod --subscription <prod-subscription-id>

az group create --name rg-nordlys-dev  --location <region> --subscription <nonprod-subscription-id>
az group create --name rg-nordlys-test --location <region> --subscription <nonprod-subscription-id>
az group create --name rg-nordlys-prod --location <region> --subscription <prod-subscription-id>
```

## Environment matrix

| | Dev | Test | Prod |
|---|---|---|---|
| Subscription | `sub-nordlys-nonprod` | `sub-nordlys-nonprod` | `sub-nordlys-prod` |
| Resource group | `rg-nordlys-dev` | `rg-nordlys-test` | `rg-nordlys-prod` |
| App Service plan | Linux B1 | Linux B1 | Linux Standard or Premium v3 |
| Slots | none | none | `staging` |
| PostgreSQL Flexible Server | Burstable | Burstable | General Purpose, zone-redundant HA |
| Network | Public endpoints, database firewall | Public endpoints, database firewall | Database and vault behind private endpoints; apps use VNet integration for outbound calls |
| Who can deploy | The pipeline (non-prod service connection) | The pipeline (non-prod service connection) | The pipeline (prod service connection), after an approval |
| Who has access | Developers: Contributor | Developers: Contributor | Developers: Reader; a small group can elevate |
| Deploy trigger | Every merge to `main` | After dev succeeds | After test succeeds and the approval is given |

## Naming convention

`<type prefix>-nordlys[-<role>]-<env>`, with the prefixes from Microsoft's Cloud Adoption Framework abbreviations.

| Resource | Prefix | Prod example |
|---|---|---|
| Resource group | `rg-` | `rg-nordlys-prod` |
| App Service plan | `plan-` | `plan-nordlys-prod` |
| Web app (Next.js) | `app-` | `app-nordlys-web-prod` |
| Web app (.NET API) | `app-` | `app-nordlys-api-prod` |
| PostgreSQL Flexible Server | `psql-` | `psql-nordlys-prod` |
| Key Vault | `kv-` | `kv-nordlys-prod` |
| Application Insights | `appi-` | `appi-nordlys-prod` |
| User-assigned managed identity | `id-` | `id-nordlys-prod` |

App, vault and server names are globally unique DNS names, so a real setup may need a short suffix. Key Vault names are
limited to 24 characters.

## Config and secrets

| Kind | Where it lives | Example |
|---|---|---|
| Plain config | App settings (environment variables in the app) | `Api__BaseUrl`, `ASPNETCORE_ENVIRONMENT` |
| Secrets | Key Vault; the app setting holds a reference, not the value | `ConnectionStrings__Db = @Microsoft.KeyVault(SecretUri=https://kv-nordlys-prod.vault.azure.net/secrets/db-connection/)` |
| Identity | One user-assigned managed identity per environment, role `Key Vault Secrets User` on that environment's vault | `id-nordlys-prod` |
| Slot-specific values | App settings marked as deployment slot settings ("sticky"), so they stay with the slot on a swap | Feature flags for the staging slot, staging-only telemetry role name |

- With a user-assigned identity, the app's `keyVaultReferenceIdentity` property must point at it; otherwise App
  Service resolves references with the system-assigned identity.
- **The `NEXT_PUBLIC_` caveat.** Next.js inlines `NEXT_PUBLIC_*` variables into the client bundle at build time. With
  one build promoted through three environments, a value baked in at build time would be the same everywhere. The fix:
  keep environment-specific values server-side (app settings read by server components and route handlers), and only
  use `NEXT_PUBLIC_*` for values that are the same in every environment.

## Next.js on App Service

| Topic | Choice |
|---|---|
| Runtime | Linux web app with the built-in Node LTS stack, not a container |
| Build output | `output: 'standalone'` in `next.config`, so the build produces `.next/standalone/server.js` with only the needed `node_modules` |
| Packaging | Copy `public/` and `.next/static/` into the standalone folder (the build does not copy them), then zip it as `web.zip` |
| Startup | Startup command `node server.js`; the server listens on the `PORT` App Service provides |
| No rebuild on deploy | `SCM_DO_BUILD_DURING_DEPLOYMENT=false`, so the deployed zip is exactly the artifact that was tested |
| API calls | Server-side only: the browser holds the session in an httpOnly cookie; server components and route handlers call the API with a Bearer token, so the browser never calls the API directly and the API needs no CORS for it |

## Release flow

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/images/lab07-release-flow-dark.png">
  <img src="../../docs/images/lab07-release-flow.png" alt="Build stage produces web.zip, api.zip and an EF Core migration bundle once; dev and test run the migration and deploy directly, test also runs smoke tests; prod needs an approval, runs an expand migration from inside the VNet, deploys to the staging slot, smoke tests it and swaps; at runtime the browser calls the Next.js web app, which calls the .NET API, which uses PostgreSQL, with Key Vault through a managed identity and Application Insights from both apps" width="860">
</picture>

Source: [`docs/diagrams/lab07-release-flow.html`](../../docs/diagrams/lab07-release-flow.html).

| Rule | Why |
|---|---|
| Build once, promote the same artifacts | What runs in prod is byte-for-byte what passed test |
| Dev and test deploy automatically; prod waits for an approval | Approvals and checks are set on the Azure DevOps environment `nordlys-prod`, not in YAML |
| One service connection per subscription, using workload identity federation | No client secret to rotate or leak, and the non-prod connection has no role on the prod subscription |
| Migrations run as a pipeline step (EF Core migration bundle), before the apps are deployed | See below |
| Prod migration runs from inside the VNet | The database has a private endpoint; a Microsoft-hosted agent cannot reach it, so a self-hosted agent in the VNet (or a container job there) runs it |
| Rollback is a second swap | The previous version is still warm in the staging slot after a swap |

**Why not migrate on app startup:** several instances would race to apply the same migration; the app identity would
need DDL rights at runtime; a failed migration would crash-loop the app instead of stopping the release; and in prod the
staging slot points at the prod database, so deploying to staging would already change prod's schema with no step in
between to stop it.

**Expand and contract.** During warm-up, swap and rollback, old and new code run against the same schema, so every
migration has to work with both. Renaming `customers.email` to `email_address` takes two releases:

| Release | Migration | Application |
|---|---|---|
| N (expand) | Add `email_address`, backfill it from `email` | Writes both columns, reads `email_address` |
| N + 1 (contract) | Drop `email` | Uses only `email_address` |

Rolling back release N leaves the old code reading `email`, which still exists and is still written.

## Pipeline sketch (illustrative, not run)

Task names and inputs follow the Microsoft Learn reference for `AzureWebApp@1` and `AzureAppServiceManage@0`. The
pipeline was never run.

```yaml
# azure-pipelines.yml (illustrative only, not run)
trigger:
  branches:
    include: [main]

stages:
- stage: Build
  jobs:
  - job: Build
    pool: { vmImage: ubuntu-latest }
    steps:
    - script: |
        cd web && npm ci && npm run build
        cp -r public .next/standalone/ && cp -r .next/static .next/standalone/.next/
        cd .next/standalone && zip -r $(Build.ArtifactStagingDirectory)/web.zip .
      displayName: Next.js standalone build
    - script: |
        dotnet test api.sln
        dotnet publish src/Api -c Release -o out/api
        cd out/api && zip -r $(Build.ArtifactStagingDirectory)/api.zip .
      displayName: .NET test and publish
    - script: |
        dotnet tool restore
        dotnet ef migrations bundle --project src/Infrastructure --startup-project src/Api \
          --self-contained -r linux-x64 -o $(Build.ArtifactStagingDirectory)/efbundle
      displayName: EF Core migration bundle
    - publish: $(Build.ArtifactStagingDirectory)
      artifact: drop

- stage: Dev
  dependsOn: Build
  jobs:
  - deployment: Deploy
    environment: nordlys-dev
    pool: { vmImage: ubuntu-latest }
    strategy:
      runOnce:
        deploy:
          steps:                      # deployment jobs download the 'drop' artifact automatically
          - script: chmod +x efbundle && ./efbundle --connection "$(DbMigratorConnection)"
            workingDirectory: $(Pipeline.Workspace)/drop
            displayName: Migrate      # secret from a Key Vault-linked variable group
          - task: AzureWebApp@1
            inputs:
              azureSubscription: sc-nordlys-nonprod
              appType: webAppLinux
              appName: app-nordlys-api-dev
              package: $(Pipeline.Workspace)/drop/api.zip
          - task: AzureWebApp@1
            inputs:
              azureSubscription: sc-nordlys-nonprod
              appType: webAppLinux
              appName: app-nordlys-web-dev
              package: $(Pipeline.Workspace)/drop/web.zip
              runtimeStack: 'NODE|22-lts'
              startUpCommand: 'node server.js'

# - stage: Test: same steps as Dev against the -test apps, plus smoke / e2e tests

- stage: Prod
  dependsOn: Test
  jobs:
  - deployment: Deploy
    environment: nordlys-prod         # approval configured on this environment
    pool: nordlys-vnet                # self-hosted agents inside the prod VNet
    strategy:
      runOnce:
        deploy:
          steps:
          - script: chmod +x efbundle && ./efbundle --connection "$(DbMigratorConnection)"
            workingDirectory: $(Pipeline.Workspace)/drop
            displayName: Migrate (expand only)
          - task: AzureWebApp@1
            inputs:
              azureSubscription: sc-nordlys-prod
              appType: webAppLinux
              appName: app-nordlys-api-prod
              deployToSlotOrASE: true
              resourceGroupName: rg-nordlys-prod
              slotName: staging
              package: $(Pipeline.Workspace)/drop/api.zip
          - task: AzureWebApp@1
            inputs:
              azureSubscription: sc-nordlys-prod
              appType: webAppLinux
              appName: app-nordlys-web-prod
              deployToSlotOrASE: true
              resourceGroupName: rg-nordlys-prod
              slotName: staging
              package: $(Pipeline.Workspace)/drop/web.zip
              runtimeStack: 'NODE|22-lts'
              startUpCommand: 'node server.js'
          - script: |
              curl -fsS "$(ApiStagingUrl)/health/ready"
              curl -fsS "$(WebStagingUrl)/"
            displayName: Warm-up and smoke test on the slot URLs
          - task: AzureAppServiceManage@0
            inputs:
              azureSubscription: sc-nordlys-prod
              Action: 'Swap Slots'
              WebAppName: app-nordlys-api-prod
              ResourceGroupName: rg-nordlys-prod
              SourceSlot: staging
          - task: AzureAppServiceManage@0
            inputs:
              azureSubscription: sc-nordlys-prod
              Action: 'Swap Slots'
              WebAppName: app-nordlys-web-prod
              ResourceGroupName: rg-nordlys-prod
              SourceSlot: staging
```

Gaps a real pipeline would close: dev and test databases need a firewall rule for the hosted agent (or the same
self-hosted pool), and the Test stage would be a template shared with Dev.

## Terraform layout sketch (illustrative, not run)

One module, one root, one `.tfvars` per environment, each with its own state.

```text
infra/
  main.tf             module "env" { source = "./modules/app-env" ... }
  variables.tf
  dev.tfvars          env = "dev",  plan_sku = "B1",   db_sku = "B_Standard_B1ms",     private_network = false
  test.tfvars         env = "test", plan_sku = "B1",   db_sku = "B_Standard_B1ms",     private_network = false
  prod.tfvars         env = "prod", plan_sku = "P0v3", db_sku = "GP_Standard_D2ds_v5", private_network = true
  modules/app-env/    plan, two web apps, PostgreSQL, vault, identity, App Insights, optional slot and networking
```

```hcl
# modules/app-env/slots.tf (illustrative only, not run)
locals {
  # Slots need Standard or higher; Free, Shared and Basic plans have none.
  slots_supported = !contains(["F1", "D1", "B1", "B2", "B3"], var.plan_sku)
}

resource "azurerm_linux_web_app_slot" "api_staging" {
  count          = local.slots_supported ? 1 : 0
  name           = "staging"
  app_service_id = azurerm_linux_web_app.api.id
  site_config {}
}
```

```bash
# Illustrative only, not run
terraform init -backend-config="key=nordlys-prod.tfstate"
terraform plan -var-file=prod.tfvars -out tfplan
```

## What I'd verify if this were deployed

- [ ] A swap keeps slot settings on their slot: a sticky setting on `staging` is still on `staging` afterwards, and
      production's value did not change.
- [ ] The prod migration runs from the self-hosted agent in the VNet and fails cleanly from a Microsoft-hosted agent.
- [ ] Rollback by swapping again restores the previous version, and the expand migration did not break it.
- [ ] Inside the VNet, the database and vault host names resolve to private IPs (private DNS zone linked to the VNet);
      from outside, the database is not reachable.
- [ ] Key Vault references show as resolved in the app settings, using the user-assigned identity.
- [ ] One request appears in Application Insights as a single end-to-end transaction from web to api to the database.
- [ ] No `NEXT_PUBLIC_*` value is used for anything that differs between environments.

Icons in the diagrams are Microsoft's Azure icons, loaded from
[benc-uk/icon-collection](https://github.com/benc-uk/icon-collection) through jsDelivr. The PNGs in `docs/images/` are
headless Chrome screenshots of the two HTML files (`?theme=light` and `?theme=dark`).
