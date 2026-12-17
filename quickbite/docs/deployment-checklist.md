# Deployment Checklist

- [ ] Confirm the AWS account, region, permissions and budget.
- [ ] Check current EKS Kubernetes version support in the selected region.
- [ ] Review `terraform plan` and expected charges before `terraform apply`.
- [ ] Create the EKS cluster and ECR repositories.
- [ ] Configure kubectl and verify worker nodes.
- [ ] Build and push 12 service images plus gateway and frontend.
- [ ] Install/configure AWS Load Balancer Controller before applying Ingress.
- [ ] Render image placeholders and apply Kubernetes manifests.
- [ ] Verify all Pods, Services, readiness probes and logs.
- [ ] Run search → cart → mock order → tracking end-to-end.
- [ ] Delete the Ingress and project resources when finished to control cost.
