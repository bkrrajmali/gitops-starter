# GitOps starter: Argo CD, Python and SLOs

A small service deployed to dev and prod from Git, with image scanning and an SLO alert.
It runs on a free local cluster. You need Docker, kubectl, Helm, kind and a GitHub account.

## 1. Publish the code
1. Create a **public** GitHub repository named `gitops-starter`.
2. Replace the placeholder with your username in lowercase (Linux/WSL):
   `grep -rl YOUR_GITHUB_USER chart argocd | xargs sed -i 's/YOUR_GITHUB_USER/your-name/g'`
3. Push to `main` and wait for the **ci** workflow to pass. It updates `chart/values-dev.yaml`.
4. In GitHub, open Packages > demo-app > Package settings and make the package public.
5. Run `git pull`, copy the tag from `values-dev.yaml` into `values-prod.yaml`, then commit and push.

## 2. Create the cluster and tools
```
kind create cluster --name gitops
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl wait -n argocd --for=condition=Available deployment --all --timeout=5m
```

## 3. Deploy with Argo CD
```
kubectl apply -f argocd/
kubectl get applications -n argocd
```
Both should become `Synced` and `Healthy`.

## 4. Prove GitOps works
- **Self-heal:** `kubectl scale deploy demo-app -n demo-prod --replicas=5`. Argo CD returns it to 2.
- **Release time:** change the app, push, and time it until the new tag runs in dev. Do it 3 times.

## 5. Cause an incident, then fix it
1. Send traffic (keep both commands running in separate terminals):
   `kubectl port-forward -n demo-dev svc/demo-app 8080:80`
   `while true; do curl -s localhost:8080 >/dev/null; sleep 0.2; done`
2. Set `failRate: "0.3"` in `values-dev.yaml`, commit and push. Argo CD checks Git about every 3 minutes.
3. The port-forward stops when the pod is replaced. Start it again.
4. Open Prometheus: `kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090`.
   At localhost:9090/alerts, wait for `DemoAppErrorBudgetBurn` to fire.
5. Roll back with `git revert HEAD` and push. Write it up in `docs/incident-report.md`.

## 6. Run the Python script
```
pip install boto3
python scripts/unused_disks.py --region ap-south-1
```
Use your own AWS account. The script only reads data.

## Clean up
`kind delete cluster --name gitops`
