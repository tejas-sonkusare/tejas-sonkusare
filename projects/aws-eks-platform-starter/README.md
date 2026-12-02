# AWS EKS Platform Engineering Starter

A portfolio-ready starter demonstrating a containerized Python service, Docker, Terraform-managed AWS EKS, Kubernetes deployment, GitHub Actions CI, and Prometheus/Grafana monitoring.

> **Status:** Starter scaffold. It has been committed as source code; it has NOT been deployed or tested against an AWS account. Update the placeholders, review the plan, and test in your own environment before describing it as deployed.

## Architecture

```text
Developer push
    |
    v
GitHub Actions ---- build + test + publish image to GHCR
    |
    v
Terraform -------- VPC + subnets + EKS cluster + managed node group
    |
    v
Kubernetes -------- Deployment + Service
    |
    v
Prometheus -------- scrapes /metrics
    |
    v
Grafana ----------- dashboards and visualization
```

## Stack

- AWS: VPC, EKS, managed node groups, IAM
- IaC: Terraform with official community modules
- Container: Docker, GitHub Container Registry
- Orchestration: Kubernetes
- CI: GitHub Actions
- Observability: Prometheus and Grafana via kube-prometheus-stack
- App: Python + Flask + Prometheus client

## Repository layout

- `app/`: tiny HTTP service with health and Prometheus metrics endpoints
- `k8s/`: Kubernetes Deployment and Service manifests
- `monitoring/`: Helm values for kube-prometheus-stack
- `terraform/`: EKS and VPC infrastructure
- `.github/workflows/`: CI, image publishing and manual Terraform workflow

## 1. Build and run the app locally

Requirements: Docker.

```bash
cd projects/aws-eks-platform-starter
docker build -t platform-demo:local ./app
docker run --rm -p 8080:8080 platform-demo:local
```

Open `http://localhost:8080/health` and `http://localhost:8080/metrics`.

## 2. Configure GitHub Actions

The image workflow publishes to GHCR. In the repository settings, enable Actions and package publishing. The workflow uses the repository's built-in `GITHUB_TOKEN`.

For AWS workflows, configure GitHub OIDC in AWS IAM and add these GitHub Actions repository secrets:

- `AWS_ROLE_TO_ASSUME`: IAM role ARN trusted for this repository via GitHub OIDC
- `TF_STATE_BUCKET`: existing S3 bucket for Terraform state
- `AWS_REGION`: deployment region, e.g. `ap-south-1`

Set `cluster_endpoint_public_access_cidrs` to your current public IP in CIDR form (for example `203.0.113.10/32`); never expose the Kubernetes API to `0.0.0.0/0`. The S3 bucket must already exist, have versioning enabled, and block public access. The backend uses S3 native state locking (`use_lockfile = true`). Restrict the IAM role to this repository and the required resources. Do not store AWS access keys in GitHub secrets.

## 3. Provision AWS EKS

Requirements: Terraform >= 1.10, AWS CLI, kubectl, Helm, and an AWS role with appropriately scoped permissions.

```bash
cd projects/aws-eks-platform-starter/terraform
terraform init \
  -backend-config="bucket=$TF_STATE_BUCKET" \
  -backend-config="key=tejas-platform/terraform.tfstate" \
  -backend-config="region=$AWS_REGION" \
  -backend-config="use_lockfile=true"
terraform fmt -check
terraform validate
terraform plan -var='cluster_endpoint_public_access_cidrs=["YOUR_PUBLIC_IP/32"]'
```

Review the plan carefully. To create infrastructure, run `terraform apply` only after understanding the resources and cost. The EKS cluster, worker nodes and single NAT Gateway incur ongoing AWS charges.

After provisioning:

```bash
aws eks update-kubeconfig --region "$AWS_REGION" --name "$(terraform output -raw cluster_name)"
kubectl get nodes
```

## 4. Deploy the app

Replace `ghcr.io/OWNER/REPOSITORY/platform-demo:latest` in `k8s/deployment.yaml` with the image published by your GitHub Actions workflow. If the GHCR package is private, configure an imagePullSecret or make the package public for this demo.

```bash
kubectl apply -f ../k8s/
kubectl rollout status deployment/platform-demo
kubectl get svc platform-demo
```

The Service is ClusterIP by default. Use port-forwarding to test it:

```bash
kubectl port-forward svc/platform-demo 8080:80
```

Then visit `http://localhost:8080/health`.

## 5. Install monitoring

Install Helm and run:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace \
  -f ../monitoring/values.yaml
```

The app exposes Prometheus metrics at `/metrics`. The included ServiceMonitor selects the app Service.

For a local Grafana session, use port-forwarding:

```bash
kubectl -n monitoring port-forward svc/monitoring-grafana 3000:80
```

Open `http://localhost:3000`. Retrieve the generated admin password from the Kubernetes secret; do not commit it.

## 6. Cleanup

Delete the app and monitoring release, then destroy AWS infrastructure when finished:

```bash
kubectl delete -f ../k8s/
helm uninstall monitoring -n monitoring
cd ../terraform
terraform destroy
```

Confirm all load balancers, EBS volumes, and other billable resources are removed. EKS, EC2, NAT Gateways, load balancers, storage and data transfer can incur charges. This is not a free-tier guarantee.

## Security notes

- No credentials or real secrets belong in this repository.
- Use GitHub OIDC, not long-lived AWS access keys.
- Keep Terraform state private and encrypted; it may contain sensitive infrastructure metadata.
- Restrict EKS endpoint access and IAM permissions for a real deployment.
- Review module versions and all Terraform plans before applying.

## Suggested portfolio extensions

1. Add Trivy image scanning and dependency scanning.
2. Add HPA and resource requests/limits tuned from load tests.
3. Add SLOs, alert rules and a runbook for common incidents.
4. Add a staging environment and a protected production approval.
5. Capture your own deployment screenshots and replace this section with verified evidence.

## What to demonstrate in an interview

Explain the infrastructure flow, why Terraform state needs locking, how GitHub OIDC avoids static AWS keys, how Kubernetes readiness/liveness probes work, and how Prometheus discovers and scrapes the app metrics.
