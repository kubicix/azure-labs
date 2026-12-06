# Resource inventory

Exported from the Azure portal (All resources, Export to CSV) on 2026-12-06. Subscription id and portal links
removed; the random suffixes in the names are not secrets.

| Stack | Resource group | Resources |
|---|---|---|
| az CLI (`cli/deploy.ps1`) | `rg-customerimport-demo` | 11 |
| Terraform (`terraform/`) | `rg-custimp-terraform` | 9 |
| Bicep (`bicep/`) | `rg-custimp-bicep` | 9 |
| **Total** | | **29** |

## az CLI (`cli/deploy.ps1`): `rg-customerimport-demo`

| Name | Type | Region |
|---|---|---|
| `psql-custimp-b0269c` | Azure Database for PostgreSQL flexible server | North Europe |
| `ca-custimp-api` | Container App | North Europe |
| `ca-custimp-web` | Container App | North Europe |
| `ca-custimp-worker` | Container App | North Europe |
| `caj-custimp-migrator` | Container Apps Job | North Europe |
| `cae-custimp` | Container Apps environment | North Europe |
| `crcustimpb0269c` | Container Registry | North Europe |
| `kv-custimp-b0269c` | Key Vault | North Europe |
| `log-custimp` | Log Analytics workspace | North Europe |
| `id-custimp` | Managed Identity | North Europe |
| `stcustimpb0269c` | Storage account | North Europe |

## Terraform (`terraform/`): `rg-custimp-terraform`

| Name | Type | Region |
|---|---|---|
| `psql-custimp-tf-h4qguc` | Azure Database for PostgreSQL flexible server | North Europe |
| `ca-tf-api` | Container App | North Europe |
| `ca-tf-web` | Container App | North Europe |
| `ca-tf-worker` | Container App | North Europe |
| `caj-tf-migrator` | Container Apps Job | North Europe |
| `crcustimptfh4qguc` | Container Registry | North Europe |
| `kv-custimp-tf-h4qguc` | Key Vault | North Europe |
| `id-custimp-tf` | Managed Identity | North Europe |
| `stcustimptfh4qguc` | Storage account | North Europe |

## Bicep (`bicep/`): `rg-custimp-bicep`

| Name | Type | Region |
|---|---|---|
| `psql-custimp-bicep-b707ff` | Azure Database for PostgreSQL flexible server | North Europe |
| `ca-bcp-api` | Container App | North Europe |
| `ca-bcp-web` | Container App | North Europe |
| `ca-bcp-worker` | Container App | North Europe |
| `caj-bcp-migrator` | Container Apps Job | North Europe |
| `crcustimpbicepb707ff` | Container Registry | North Europe |
| `kv-custimp-bcp-b707ff` | Key Vault | North Europe |
| `id-custimp-bicep` | Managed Identity | North Europe |
| `stcustimpbcpb707ff` | Storage account | North Europe |

The Container Apps environment `cae-custimp` (in `rg-customerimport-demo`) hosts the apps of all three stacks.
