Vagrant.configure("2") do |config|
  # Shared folder between host and each VM
  config.vm.synced_folder ".", "/vagrant"

  # VirtualBox settings (applies to all VMs)
  config.vm.provider "virtualbox" do |vb|
    vb.memory = "1024"
    vb.cpus = 1
    vb.customize ["modifyvm", :id, "--uartmode1", "disconnected"]   # fixes the /dev/null error on WSL
  end

  # Host1
  config.vm.define "host1" do |host1|
    host1.vm.box = "ubuntu/focal64"
    host1.vm.hostname = "host1"
    host1.vm.network "private_network", ip: "192.168.56.10"
  end

  # Host2
  config.vm.define "host2" do |host2|
    host2.vm.box = "ubuntu/focal64"
    host2.vm.hostname = "host2"
    host2.vm.network "private_network", ip: "192.168.56.11"
  end
end