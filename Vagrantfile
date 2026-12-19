# COMP1704 – Lab Kubernetes: cụm k3s 3 node (1 server + 2 agent) trên libvirt/KVM
# Yêu cầu máy host: >= 12 GB RAM (VM dùng 7 GB), 4 lõi CPU, ảo hóa (VT-x/AMD-V) đã bật trong BIOS
NODES = [
  { name: "k3s-server", ip: "192.168.56.30", cpus: 2, mem: 3072 },
  { name: "k3s-agent1", ip: "192.168.56.31", cpus: 1, mem: 2048 },
  { name: "k3s-agent2", ip: "192.168.56.32", cpus: 1, mem: 2048 },
]

Vagrant.configure("2") do |config|
  config.vm.box = "bento/ubuntu-24.04"
  config.vm.box_check_update = false
  config.vm.boot_timeout = 600

  config.vm.synced_folder ".", "/vagrant", type: "nfs", nfs_version: 4, nfs_udp: false
    # config.vm.synced_folder ".", "/vagrant", type: "rsync",
    # rsync__exclude: [".git/", ".vagrant/"]

  config.vm.provider :libvirt do |libvirt|
    libvirt.driver = "kvm"
    libvirt.uri = "qemu:///system"
    libvirt.cpu_mode = "host-passthrough"
    libvirt.default_prefix = "comp1704"
    libvirt.machine_virtual_size = 64
    # Mạng quản trị (vai trò card NAT): SSH của Vagrant + Internet cho VM.
    libvirt.management_network_name = "vagrant-libvirt"
    libvirt.management_network_address = "192.168.121.0/24"
    libvirt.management_network_mode = "nat"
  end


  NODES.each do |n|
    config.vm.define n[:name] do |node|
      node.vm.hostname = n[:name]
      # Mạng host-only tương đương: cô lập, không NAT/routing ra ngoài,
      # IP tĩnh .30/.31/.32, host ở .1 để trình duyệt/curl truy cập được cụm.
      node.vm.network "private_network", ip: n[:ip],
      netmask: "255.255.255.0",
      libvirt__network_name: "comp1704-hostonly",
      libvirt__host_ip: "192.168.56.1",
      libvirt__dhcp_enabled: false,
      libvirt__forward_mode: "none",
      libvirt__always_destroy: false
      node.vm.provider :libvirt do |libvirt|
        libvirt.cpus = n[:cpus]
        libvirt.memory = n[:mem]
        libvirt.title = n[:name]
      end
      # IP tĩnh cho eth1 trong guest; không phụ thuộc bước cấu hình một lần của plugin
      node.vm.provision "shell", path: "scripts/netplan.sh", args: n[:ip]
      # Chỉ chuẩn bị hệ điều hành; cài k3s làm tay ở Task 2 để hiểu từng bước
      node.vm.provision "shell", path: "scripts/common.sh"
    end
  end
end
