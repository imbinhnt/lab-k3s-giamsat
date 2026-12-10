#!/usr/bin/env bash
# Chạy trên MÁY HOST, trong thư mục lab: đóng gói image diem-sv và nạp vào cả 3 node
# (k3s dùng containerd, không đọc image của Docker trên host)
set -euo pipefail
IMAGE="${IMAGE:-diemsv:1.3}"
TAR="diemsv-${IMAGE##*:}.tar"

docker build -t "$IMAGE" .
docker save "$IMAGE" -o "$TAR"          # thư mục lab = /vagrant trong VM
for n in k3s-server k3s-agent1 k3s-agent2; do
  echo "== $n"
  vagrant ssh "$n" -c "sudo k3s ctr -n k8s.io images import /vagrant/$TAR"
done
