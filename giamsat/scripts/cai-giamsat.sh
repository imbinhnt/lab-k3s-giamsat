#!/usr/bin/env bash
# Cài kube-prometheus-stack, Loki, Alloy lên cụm k3s (chạy trên k3s-server).
# Chạy từng phần theo Task 2 và Task 4; script này dùng để cài lại nhanh.
set -euo pipefail
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
V=/vagrant/giamsat/helm

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana-community https://grafana-community.github.io/helm-charts   # chart Loki (từ 03/2026)
helm repo add grafana https://grafana.github.io/helm-charts                       # chart Alloy [CẦN KIỂM CHỨNG]
helm repo update

helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \
  -n monitoring --create-namespace -f "$V/values-kps.yaml" --wait --timeout 10m

helm upgrade --install loki grafana-community/loki \
  -n loki --create-namespace -f "$V/values-loki.yaml" --wait --timeout 10m

helm upgrade --install alloy grafana/alloy \
  -n monitoring -f "$V/values-alloy.yaml" --wait --timeout 5m

helm list -A
