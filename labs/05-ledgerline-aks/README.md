# Lab 05 · Ledgerline on AKS with Terraform and Helm

![AKS](https://img.shields.io/badge/AKS-1.37.2-0078D4)
![Terraform](https://img.shields.io/badge/Terraform-azurerm_5.16.0-7B42BC?logo=terraform&logoColor=white)
![Helm](https://img.shields.io/badge/Helm-4-0F1689?logo=helm&logoColor=white)
![Result](https://img.shields.io/badge/end--to--end-passed-success)

A whole .NET 10 microservices system deployed once to a one-node Azure Kubernetes Service cluster, served over HTTPS
with a Let's Encrypt certificate, verified from the public internet, and then stopped.

The application is [Ledgerline](https://github.com/kubicix/ledgerline), a public portfolio project: a payments and
ledger system with nine .NET services (gateway, payments, accounts, risk, notifications, a simulated bank, reporting,
reconciliation and a Blazor web UI), Keycloak, PostgreSQL, MongoDB, Kafka, RabbitMQ, Redis and Grafana LGTM. The code
of this deployment lives in that repo and is linked below, not copied here. It was added in
[kubicix/ledgerline#39](https://github.com/kubicix/ledgerline/pull/39).

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../docs/images/lab05-architecture-dark.svg">
  <img src="../../docs/images/lab05-architecture.svg" alt="Ledgerline on Azure: one HTTPS host on an Azure load balancer in front of Traefik, which routes to the web UI, the gateway and the ledgerline realm of Keycloak in a one-node AKS cluster; images come from Azure Container Registry, all created by Terraform." width="860">
</picture>

| Concern | Choice |
|---|---|
| 🧱 Compute | AKS, Free tier, Kubernetes 1.37.2, one node `Standard_D4as_v5` (4 vCPU, 16 GiB), Azure CNI overlay |
| 📍 Region | `swedencentral` (`westeurope` refused new resources, see below) |
| 📦 Images | Container Registry (Basic, admin user off); the kubelet identity pulls through an `AcrPull` role assignment |
| 🌐 Ingress | Traefik (chart 43.2.0) on an Azure load balancer with a DNS label; one host, routed by path |
| 🔒 TLS | cert-manager v1.21.3 with a Let's Encrypt ClusterIssuer (HTTP-01); port 80 only redirects to HTTPS |
| 🪪 Auth | Keycloak routed only at `/realms/ledgerline` and `/resources`; the master realm and the admin console are not routed |
| 🔭 Private | Grafana (LGTM) and Mailpit have no route; reached with `kubectl port-forward` |
| 🗄️ Data | The chart's in-cluster, single-replica databases and brokers on Azure Disks |

Why AKS and not Container Apps (lab 01's platform): the Kafka and RabbitMQ consumers cannot scale to zero, and
PostgreSQL, Kafka and MongoDB on Azure Files risk corruption. The existing Helm chart already ran the whole stack on
kind, so the Azure side needed only Terraform and a values file. The decision and the rejected alternatives are in
[ADR 0012](https://github.com/kubicix/ledgerline/blob/main/docs/adr/0012-azure-demo-deployment.md).

## The code (in the Ledgerline repo)

| Piece | What it does |
|---|---|
| [`deploy/azure/terraform/`](https://github.com/kubicix/ledgerline/tree/main/deploy/azure/terraform) | Resource group, registry, cluster, `AcrPull` role assignment; azurerm 5.16.0 and random 3.9.1 pinned |
| [`scripts/azure-deploy.sh`](https://github.com/kubicix/ledgerline/blob/main/scripts/azure-deploy.sh) | Reads the Terraform outputs, installs Traefik and cert-manager, builds and pushes the nine images, installs the chart |
| [`deploy/azure/values-azure.yaml`](https://github.com/kubicix/ledgerline/blob/main/deploy/azure/values-azure.yaml) | Static chart values for Azure: Phase 2 and the UI on, Traefik Ingress with the `letsencrypt` issuer, forwarded headers, Kafka log directory; host-dependent values come from the script |
| [`deploy/azure/cluster-issuer.yaml`](https://github.com/kubicix/ledgerline/blob/main/deploy/azure/cluster-issuer.yaml) | The Let's Encrypt ClusterIssuer |
| [`docs/azure.md`](https://github.com/kubicix/ledgerline/blob/main/docs/azure.md) | Full write-up: deploy, verification, pause, teardown, cost, known limits |

### Run it

```bash
# Prerequisites: az login, 4 regional vCPUs of quota, Terraform 1.9+, Helm 4, kubectl, Docker, Git Bash
export ARM_SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
terraform -chdir=deploy/azure/terraform init
terraform -chdir=deploy/azure/terraform plan -out=demo.tfplan
terraform -chdir=deploy/azure/terraform apply demo.tfplan

export LETSENCRYPT_EMAIL=you@example.org    # ACME account address; never written to a file
./scripts/azure-deploy.sh
```

The Keycloak admin password is generated once per cluster into a git-ignored file. Re-running the script upgrades the
release in place.

## Results (2026-12-11)

The numbered links point to the evidence files in the Ledgerline repo
([`docs/results/azure/`](https://github.com/kubicix/ledgerline/tree/main/docs/results/azure)).

| Check | Result |
|---|---|
| Terraform apply | ✅ registry, cluster and role assignment created; cluster in 4m16s ([01](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/01-terraform-apply.txt)) |
| First deploy | ✅ 10m42s, every pod `Running` ([02](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/02-deploy-first-run.txt)) |
| Certificate | ✅ `ledgerline-tls` READY `True`, issued by Let's Encrypt (YR2) ([03](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/03-certificate.txt)) |
| OIDC issuer | ✅ discovery `issuer` is `https://<host>/realms/ledgerline` ([04](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/04-discovery-issuer.txt)) |
| Plain HTTP | ✅ `308` to `https://`, also for the token endpoint ([05](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/05-http-redirect.txt)) |
| Smoke flow | ✅ `SMOKE OK: alice=6000 bob=2500 shop=1500 trial=0 emails>=4` ([06](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/06-smoke.txt)) |
| Reporting and Reconciliation | ✅ statement `200`, both pods `1/1 Running` ([07](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/07-reporting-statement.txt)) |
| Keycloak exposure | ✅ master realm, admin console, management endpoints and 13 traversal and encoding variants: none reached Keycloak ([08](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/08-public-exposure-probes.txt)) |
| Proxy headers | ✅ spoofed `X-Forwarded-*` and `Forwarded` change no URL; OIDC cookies are `Secure` ([08](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/08-public-exposure-probes.txt)) |
| Re-deploy | ✅ second run took the single-upgrade path in 5m44s, new image tag on all nine app pods ([09](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/09-deploy-second-run.txt)) |
| Browser | ✅ alice signs in through Keycloak, transfers 10.00 TRY to bob, the statement shows it (screenshots below) |
| Tracing | ✅ one trace of the browser transfer spans 6 services: web, gateway, payments, risk, accounts, notifications ([18](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/18-trace-services.txt)) |
| Cluster | ✅ one node `v1.37.2`, 35 pods `Running` ([17](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/17-kubectl-get-all.txt)) |
| Stopped | ✅ `az aks stop`, power state `Stopped` ([19](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/19-aks-stop.txt)) |

Status: the cluster was **stopped** with `az aks stop` on 2026-12-11, **not destroyed**. Stopped, the node is
deallocated; the registry, disks, load balancer and public IP still bill. `terraform destroy` removes everything.

Not verified: high availability (one node), a restore after `az aks start`, and the measured cost (to be added after
the teardown).

| | |
|---|---|
| ![Keycloak login page of the ledgerline realm on the public host](screenshots/10-keycloak-login.jpg) | ![A transfer of 10.00 TRY from alice to bob, status Completed](screenshots/12-transfer-completed.jpg) |
| Keycloak login, served on the public host | Transfer of 10.00 TRY, status `Completed` |
| ![Alice's statement from the Reporting read model, the browser transfer on top](screenshots/13-statement.jpg) | ![Tempo trace of the browser transfer: web, gateway, payments](screenshots/14-grafana-trace-web-gateway-payments.jpg) |
| The statement from the Reporting read model | The same transfer in Tempo: 6 services, 101 spans |

## What broke, and what I learned

| ⚠️ Problem | Cause | Fix |
|---|---|---|
| `RequestDisallowedByAzure: The selected region is currently not accepting new customers` for the registry and the cluster | `westeurope` refused new resources for this subscription ([00](https://github.com/kubicix/ledgerline/blob/main/docs/results/azure/00-region-check.txt)) | Checked 8 European regions; only `swedencentral` offered `Standard_D4as_v5`, so it became the default |
| Quota of 4 regional vCPUs | Free trial, cannot be raised | One 4-vCPU node; automatic upgrades and node auto-provisioning off, so no surge node is ever needed |
| Browser login needs HTTPS | The web app's OIDC correlation and nonce cookies are `SameSite=None`, which browsers accept only with `Secure` | Traefik, cert-manager and Let's Encrypt; plain HTTP is not an option |
| Kafka on a fresh Azure Disk | `lost+found` sits at the mount root, which Kafka would read as a bad partition directory | Kafka writes to `/var/lib/kafka/data/logs` ([ADR 0012](https://github.com/kubicix/ledgerline/blob/main/docs/adr/0012-azure-demo-deployment.md#consequences)) |
| cert-manager upgrade on re-run | AKS's admissions enforcer edits the webhook's `namespaceSelector` | `--force-conflicts` on the upgrade ([ADR 0012](https://github.com/kubicix/ledgerline/blob/main/docs/adr/0012-azure-demo-deployment.md#consequences)) |

## Security notes and known limits

- No secret is in either repo: the Keycloak admin password, Terraform state and kubeconfig stay git-ignored on the
  machine that deployed; the Let's Encrypt address is passed as an environment variable only.
- Only the application realm of Keycloak is public. Grafana and Mailpit are private.
- One node, no high availability. The databases and brokers are the chart's dev-grade, single-replica ones.
- The demo realm users and their passwords are public development values.
- No HSTS: the first request typed as `http://` goes out unencrypted before the redirect.
- Terraform state is local; a team setup would use a locked remote backend in Azure Storage.

Diagram: Azure service icons from Microsoft's [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/),
used under Microsoft's terms for architecture diagrams. Traefik, Let's Encrypt and Grafana logos:
[Simple Icons](https://simpleicons.org/) (CC0). Terraform and Keycloak glyphs: Tabler Icons (MIT) and Simple Icons
(CC0). Source:
[architecture-azure.html](https://github.com/kubicix/ledgerline/blob/main/docs/diagrams/architecture-azure.html).
