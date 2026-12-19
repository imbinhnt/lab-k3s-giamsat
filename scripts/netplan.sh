#!/usr/bin/env bash
# Gán IP tĩnh cho card mạng riêng eth1 (mạng comp1704-hostonly).
# Plugin vagrant-libvirt chỉ cấu hình mạng trong guest khi tạo máy lần đầu,
# nên provision này bảo đảm IP tĩnh kể cả khi bước đó bị lỡ hoặc reload máy.
set -euo pipefail

ip="$1"

cat > /etc/netplan/50-vagrant.yaml <<YAML
network:
  version: 2
  renderer: networkd
  ethernets:
    eth1:
      addresses:
        - ${ip}/24
YAML

chmod 600 /etc/netplan/50-vagrant.yaml
netplan apply
echo "netplan.sh: eth1 = ${ip}/24 trên $(hostname)"
