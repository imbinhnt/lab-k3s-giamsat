#!/usr/bin/env bash
# Chuẩn bị chung cho mọi node (Vagrant chạy bằng root khi provision)
set -euo pipefail

# Phân giải tên các node trong cụm
cat >> /etc/hosts <<'HOSTS'
192.168.56.30 k3s-server
192.168.56.31 k3s-agent1
192.168.56.32 k3s-agent2
HOSTS

# Kubernetes khuyến nghị tắt swap
swapoff -a
sed -i '/\sswap\s/ s/^/#/' /etc/fstab

timedatectl set-timezone Asia/Ho_Chi_Minh
echo "common.sh: xong trên $(hostname)"
