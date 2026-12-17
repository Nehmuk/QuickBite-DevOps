# QuickBite – Cloud-Native Food Delivery Microservices

QuickBite is an original learning/demo food-delivery application built to demonstrate a multi-service architecture, Docker containerization, Kubernetes manifests and AWS EKS infrastructure.

> **Scope and honesty:** This repository includes 12 functional FastAPI microservices, an API gateway, a browser UI, Dockerfiles, Docker Compose, Kubernetes manifests, Terraform for EKS/ECR/VPC, a CI workflow and documentation. The services currently use in-memory demo data, not production databases. This is a working learning baseline, not a production-ready payment or ordering platform. AWS resources have not been created by generating this repository.

## 1. Architecture

See [docs/architecture.md](docs/architecture.md) for Mermaid architecture and order sequence diagrams.

### 12 microservices

| Service | Port | Responsibility |
|---|---:|---|
| user-service | 8001 | Registration, login and profiles |
| restaurant-service | 8002 | Restaurant listings and status |
| menu-service | 8003 | Menu items, prices and availability |
| search-service | 8004 | Searches restaurant and menu APIs |
| cart-service | 8005 | Cart operations and totals |
| order-service | 8006 | Order orchestration |
| payment-service | 8007 | Mock payment transactions |
| inventory-service | 8008 | Stock availability and reservation |
| delivery-service | 8009 | Delivery partner assignment |
| tracking-service | 8010 | Order status timeline |
| notification-service | 8011 | In-app notification records |
| review-service | 8012 | Ratings and reviews |

Supporting workloads: `api-gateway` and `frontend`. The load generator is not included in the 12-service count.

## 2. Repository structure

```text
quickbite/
├── src/
│   ├── common/                  # Shared HTTP helper
│   ├── frontend/                # Browser UI and Nginx container
│   ├── api-gateway/              # HTTP routing gateway
│   └── <12 microservice dirs>/   # Each has main.py, requirements, Dockerfile
├── kubernetes-manifests/         # Deployment + ClusterIP Service per workload
├── terraform/                    # VPC, EKS, ECR infrastructure
├── docs/                          # Architecture and service catalog
├── .github/workflows/             # ECR image build/push workflow
├── docker-compose.yml
└── README.md
```

## 3. Prerequisites

For local development:
- Docker Desktop / Docker Engine with Compose plugin
- Git
- A modern browser

For AWS:
- An AWS account and an IAM identity allowed to create VPC, EKS, EC2, IAM and ECR resources
- AWS CLI v2 configured (`aws configure` or an approved SSO profile)
- Terraform >= 1.6
- kubectl compatible with the EKS Kubernetes version
- Helm 3 (for AWS Load Balancer Controller)
- `jq` (optional)

Use a cost-aware AWS region. Terraform defaults to `ap-south-1` (Mumbai). Check current AWS pricing before provisioning. EKS control plane, EC2 worker nodes, NAT Gateway, EBS and load balancers can all incur charges.

## 4. Run locally with Docker Compose

From the repository root:

```bash
docker compose up --build -d
docker compose ps
```

Open:
- Frontend: http://localhost:3000
- API Gateway health: http://localhost:8080/health
- Interactive API docs: http://localhost:8001/docs (User Service), or the other service ports.

Try the demo flow:
1. Open http://localhost:3000.
2. Search for `biryani`.
3. Add Paneer Biryani to the cart.
4. Place a mock order.
5. Inspect the order response, payment transaction, assigned delivery partner and tracking event.

Useful commands:

```bash
docker compose logs -f
docker compose logs -f order-service
docker compose down
```

Data is held in each service process memory. Restarting a container resets its demo data. This is intentional for a simple first deployment; persistent data stores are a production-hardening task.

## 5. Build images manually

All backend Dockerfiles use repository root as build context because they copy `src/common`:

```bash
docker build -f src/user-service/Dockerfile -t quickbite-user-service:v1 .
docker build -f src/order-service/Dockerfile -t quickbite-order-service:v1 .
```

Build all 12 application services:

```bash
for service in user-service restaurant-service menu-service search-service cart-service order-service payment-service inventory-service delivery-service tracking-service notification-service review-service; do
  docker build -f "src/$service/Dockerfile" -t "quickbite-$service:v1" .
done
```

Build gateway and frontend:

```bash
docker build -f src/api-gateway/Dockerfile -t quickbite-api-gateway:v1 .
docker build -t quickbite-frontend:v1 src/frontend
```

## 6. Provision AWS infrastructure with Terraform

**Do not run `terraform apply` until you have reviewed the plan and cost implications.** The default configuration creates a VPC with a NAT Gateway, an EKS cluster, EC2 managed worker nodes and 14 ECR repositories.

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars if required.
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=tfplan
terraform show tfplan
# Only after reviewing cost, IAM and resource changes:
terraform apply tfplan
```

Terraform outputs the EKS cluster name, endpoint, ECR repository URLs and kubectl configuration command.

Configure kubectl (run from repository root, substitute your region/cluster):

```bash
aws eks update-kubeconfig --region ap-south-1 --name quickbite-eks
kubectl get nodes
```

If Terraform fails due to unavailable Kubernetes version in your region, update `cluster_version` in `terraform/variables.tf` to an EKS version currently supported in your selected region, then run `terraform plan` again.

## 7. Build and push to ECR

After Terraform has created ECR repositories:

```bash
export AWS_REGION=ap-south-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com"
```

Build, tag and push the 12 services:

```bash
for service in user-service restaurant-service menu-service search-service cart-service order-service payment-service inventory-service delivery-service tracking-service notification-service review-service; do
  docker build -f "src/$service/Dockerfile" -t "quickbite-$service:v1" .
  docker tag "quickbite-$service:v1" "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/quickbite-$service:v1"
  docker push "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/quickbite-$service:v1"
done
```

Build and push the gateway:

```bash
docker build -f src/api-gateway/Dockerfile -t quickbite-api-gateway:v1 .
docker tag quickbite-api-gateway:v1 "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/quickbite-api-gateway:v1"
docker push "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/quickbite-api-gateway:v1"
```

Build and push the frontend:

```bash
docker build -t quickbite-frontend:v1 src/frontend
docker tag quickbite-frontend:v1 "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/quickbite-frontend:v1"
docker push "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/quickbite-frontend:v1"
```

## 8. Deploy to EKS

The manifests use shell-style placeholders for the AWS account and region. Substitute them before applying:

```bash
export AWS_REGION=ap-south-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
mkdir -p /tmp/quickbite-rendered
for f in kubernetes-manifests/*.yaml; do
  envsubst < "$f" > "/tmp/quickbite-rendered/$(basename "$f")"
done
kubectl apply -f /tmp/quickbite-rendered/namespace.yaml
kubectl apply -k /tmp/quickbite-rendered
```

If `envsubst` is not installed, install the `gettext` package for your OS. Alternatively, replace the `${AWS_ACCOUNT_ID}` and `${AWS_REGION}` placeholders manually in the manifest files.

Check rollout and services:

```bash
kubectl get pods -n quickbite
kubectl get deployments -n quickbite
kubectl get services -n quickbite
kubectl rollout status deployment/order-service -n quickbite
kubectl logs deployment/order-service -n quickbite
```

### Expose the frontend

The included Ingress expects the AWS Load Balancer Controller to be installed and configured for your cluster. Install it using the current AWS EKS documentation for your cluster version and region, including its IAM policy and service account/Pod Identity setup. Then:

```bash
kubectl get ingress -n quickbite
```

Wait for the ALB address to appear, then open it in a browser. Do not expect an external address until the controller and AWS load balancer provisioning are complete.

## 9. CI/CD

`.github/workflows/build-push.yml` demonstrates building and pushing all service images to ECR using GitHub Actions OIDC. Before enabling it:
1. Create an AWS IAM role trusted by your GitHub repository's OIDC identity.
2. Grant only the ECR permissions required for the repositories.
3. Add the role ARN as GitHub repository secret `AWS_GITHUB_ACTIONS_ROLE_ARN`.
4. Adjust the workflow region if necessary.

This starter workflow builds and pushes images. Add a reviewed deployment job (for example, `kubectl set image` or Helm upgrade) after your EKS authentication and deployment permissions are configured.

## 10. Monitoring

For a learning cluster, install the Prometheus community `kube-prometheus-stack` Helm chart after reviewing its resource requirements:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring --create-namespace
```

This provides cluster metrics and Grafana dashboards. Application-specific Prometheus instrumentation and CloudWatch log forwarding are future enhancements; they are not preconfigured in this starter.

## 11. API examples

Search:
```bash
curl "http://localhost:8080/search?q=biryani"
```

Add item to cart:
```bash
curl -X POST http://localhost:8080/cart/items \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"u-1001","item_id":"m-101","quantity":1}'
```

Place a mock order:
```bash
curl -X POST http://localhost:8080/orders \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"u-1001","address":"Whitefield, Bengaluru","payment_method":"MOCK"}'
```

Track order (replace the sample ID with the returned `order_id`):
```bash
curl http://localhost:8080/tracking/ord-REPLACE
```

## 12. Security and production hardening

This project is an educational baseline. Before production:
- Replace in-memory data with durable databases and backups.
- Hash passwords (Argon2/bcrypt), implement real authentication, JWT validation and authorization. The included demo login is not production security.
- Add idempotency keys, transactional outbox and saga compensations to order/payment/inventory flow.
- Use a real durable message broker for asynchronous events.
- Use AWS Secrets Manager or Parameter Store and workload identity; do not commit secrets.
- Add TLS, WAF, network policies, pod security standards, image signing and vulnerability gates.
- Add automated unit/integration tests and load tests.
- Configure multi-AZ resilience and database recovery.
- Payment service is a mock only; never send real card details.

## 13. Cleanup AWS resources

Destroying the cluster and network prevents ongoing infrastructure charges. First remove Kubernetes Ingress so the AWS load balancer can be deleted:

```bash
kubectl delete ingress quickbite -n quickbite --ignore-not-found
kubectl delete namespace quickbite
```

Then, after confirming this Terraform state manages only this project and you intend to delete it:

```bash
cd terraform
terraform plan -destroy
terraform destroy
```

ECR repositories are configured with `force_delete = false`; delete their images/repositories explicitly if they still contain images and you want them removed. Never run destroy against a shared state or infrastructure you do not own.

## 14. Troubleshooting

- `ImagePullBackOff`: check ECR URI/tag, node IAM permissions and region/account.
- `CrashLoopBackOff`: inspect `kubectl logs` and `kubectl describe pod`.
- `Pending` pods: inspect node capacity, subnet IPs and events.
- `Ingress` has no address: check AWS Load Balancer Controller logs, IAM permissions, subnet tags and security groups.
- Service call returns 502: verify the downstream service is ready and the Kubernetes service DNS/port is correct.
- Order fails at stock reservation: inspect Inventory Service; demo inventory starts with 50 units per seeded item.

## 15. License

This original learning project is provided for educational use. Review dependency licenses before redistribution.
