#!/usr/bin/env bash
# Cài Helm 3 trên k3s-server bằng script chính thức của dự án Helm.
# Chạy: bash /vagrant/giamsat/scripts/cai-helm.sh
set -euo pipefail
curl -fsSL -o /tmp/get_helm.sh https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3
head -20 /tmp/get_helm.sh            # thói quen tốt: xem script trước khi chạy
bash /tmp/get_helm.sh
helm version
