#!/usr/bin/env bash
# Chạy trên MÁY HOST: kiểm tra nhanh kết quả cuối lab qua Ingress
set -euo pipefail
HOST_HDR="Host: diemsv.lab.local"
for ip in 192.168.56.30 192.168.56.31 192.168.56.32; do
  printf '%s  /health -> ' "$ip"
  curl -s -m 5 -H "$HOST_HDR" "http://$ip/health" || echo "LỖI"
  echo
done
curl -s -m 5 -H "$HOST_HDR" -X POST "http://192.168.56.30/api/diem" \
  -d '{"mssv":"48010001","ho_ten":"Nguyen Van A","diem":8.5}'
echo
curl -s -m 5 -H "$HOST_HDR" "http://192.168.56.30/api/diem"
echo
