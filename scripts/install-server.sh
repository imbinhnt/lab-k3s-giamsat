#!/usr/bin/env bash
# Cài k3s server (control plane + node chạy Pod) trên k3s-server.
# Chạy: sudo bash /vagrant/scripts/install-server.sh
set -euo pipefail
K3S_VERSION="${K3S_VERSION:-v1.36.3+k3s1}"
NODE_IP="${NODE_IP:-192.168.56.30}"

# Card mạng mang IP 192.168.56.x
# (card NAT của Vagrant có IP 10.0.2.15 trùng nhau trên mọi VM)
IFACE=$(ip -o -4 addr show | awk -v ip="$NODE_IP" '$4 ~ "^" ip "/" {print $2}')
if [ -z "$IFACE" ]; then
  echo "Không tìm thấy card mạng có IP $NODE_IP" >&2
  exit 1
fi

curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION="$K3S_VERSION" sh -s - server \
  --node-ip "$NODE_IP" --flannel-iface "$IFACE" \
  --tls-san "$NODE_IP" --write-kubeconfig-mode 0644

# Chia sẻ token, kubeconfig qua /vagrant (CHỈ dùng trong lab)
cp /var/lib/rancher/k3s/server/node-token /vagrant/.k3s-token
sed "s/127.0.0.1/$NODE_IP/" /etc/rancher/k3s/k3s.yaml > /vagrant/kubeconfig
echo "Xong. Kiểm tra: kubectl get nodes -o wide"
