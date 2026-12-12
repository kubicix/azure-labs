# Resource inventory

Read with `az resource list -g rg-custimp-appservice` on 2026-12-12. Subscription id removed. The random
suffix is replaced with `<suffix>`: an App Service app's name is also its public host name.

| Name | Type | Region |
|---|---|---|
| `asp-custimp` | App Service plan (Linux, B2) | Sweden Central |
| `app-custimp-api-<suffix>` | App Service (web app, container) | Sweden Central |
| `app-custimp-web-<suffix>` | App Service (web app, container) | Sweden Central |
| `app-custimp-worker-<suffix>` | App Service (web app, container) | Sweden Central |
| `psql-custimp-as-<suffix>` | Azure Database for PostgreSQL flexible server | UK South |
| `crcustimpas<suffix>` | Container Registry | UK South |
| `kv-custimp-as-<suffix>` | Key Vault | UK South |
| `stcustimpas<suffix>` | Storage account (share `uploads`) | UK South |
| `id-custimp-as` | Managed Identity | UK South |
| `ci-custimp-migrator` | Container Instances (container group) | UK South |

**Total: 10.** Role assignments (`AcrPull`, `Key Vault Secrets User`), the four vault secrets, the database and its
firewall rule are child resources and are not listed.
