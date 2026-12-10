# COMP1704 – Lab tích hợp: cụm Kubernetes k3s 3 node, triển khai diem-sv và giám sát
## Yêu cầu máy host (Linux)
- 12 GB RAM (3 VM dùng 7 GB), 4 lõi CPU, bật ảo hóa VT-x/AMD-V trong BIOS
- libvirt/KVM đang chạy, user thuộc nhóm `libvirt`
- Vagrant + plugin: `vagrant plugin install vagrant-libvirt`
- Trên Fedora: `sudo dnf install @virtualization vagrant vagrant-libvirt`
Hướng dẫn chi tiết: Lab_K8s_GiamSat_TichHop.docx (6 tiết, 2 buổi)

Buổi 1 – Kubernetes
1. `vagrant up` – k3s-server (192.168.56.30, 3 GB), k3s-agent1 (.31, 2 GB), k3s-agent2 (.32, 2 GB)
2. `vagrant ssh k3s-server` → `sudo bash /vagrant/scripts/install-server.sh`
3. `vagrant ssh k3s-agent1 -c "sudo bash /vagrant/scripts/install-agent.sh 192.168.56.31"` (agent2: .32)
4. Trên host: `bash scripts/import-image.sh` (cần Docker; không có → fallback/)
5. Trên server: `kubectl apply -k /vagrant/k8s`; kiểm tra từ host: `bash scripts/kiem-tra.sh`
6. Vận hành: `k8s/lab/` (web: scale, rolling update, rollback, drain)

Buổi 2 – Giám sát (thư mục giamsat/)
7. `bash /vagrant/giamsat/scripts/cai-helm.sh`; cài stack theo tài liệu (hoặc `giamsat/scripts/cai-giamsat.sh`)
8. `kubectl apply -f /vagrant/giamsat/k8s/` theo từng Task; luật cảnh báo kiểm thử bằng promtool trong `giamsat/tests/`

KHÔNG nộp/commit: .k3s-token, kubeconfig, *.tar, .vagrant/, mật khẩu Grafana.
Chỉ chạy trong máy ảo của lab.
