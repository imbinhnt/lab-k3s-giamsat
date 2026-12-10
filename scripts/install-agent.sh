#!/usr/bin/env bash
# Cài k3s agent (node chạy Pod) và nối vào server.
# Chạy: sudo bash /vagrant/scripts/install-agent.sh 192.168.56.31
set -euo pipefail
K3S_VERSION="${K3S_VERSION:-v1.36.3+k3s1}"
SERVER_IP="${SERVER_IP:-192.168.56.30}"
NODE_IP="${1:?Cú pháp: install-agent.sh <IP của node này>}"
TOKEN_FILE=/vagrant/.k3s-token

if [ ! -s "$TOKEN_FILE" ]; then
  echo "Chưa có $TOKEN_FILE – hãy cài server trước" >&2
  exit 1
fi
IFACE=$(ip -o -4 addr show | awk -v ip="$NODE_IP" '$4 ~ "^" ip "/" {print $2}')
if [ -z "$IFACE" ]; then
  echo "Không tìm thấy card mạng có IP $NODE_IP" >&2
  exit 1
fi

curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION="$K3S_VERSION" \
  K3S_URL="https://$SERVER_IP:6443" K3S_TOKEN="$(cat "$TOKEN_FILE")" \
  sh -s - agent --node-ip "$NODE_IP" --flannel-iface "$IFACE"
echo "Xong. Trên k3s-server: kubectl get nodes"
