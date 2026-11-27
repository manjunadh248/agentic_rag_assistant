#!/usr/bin/env bash
# ==============================================================================
# Automated Nagios Core 4.x Native Installer for Ubuntu 24.04 LTS / WSL2
# ==============================================================================
set -e

echo "=== Starting Nagios Core Native Installation on Ubuntu 24.04 ==="

# 1. Update Apt and Install Required Build Tools & Apache
sudo apt-get update
sudo apt-get install -y autoconf gcc libc6 make wget unzip apache2 apache2-utils \
    libapache2-mod-php libgd-dev libssl-dev bc gawk dc build-essential snmp libnet-snmp-perl \
    gettext curl dnsutils

# 2. Download and Extract Nagios Core
cd /tmp
NAGIOS_VER="4.5.2"
if [ ! -f "nagios-${NAGIOS_VER}.tar.gz" ]; then
    wget -O "nagios-${NAGIOS_VER}.tar.gz" "https://github.com/NagiosEnterprises/nagioscore/releases/download/nagios-${NAGIOS_VER}/nagios-${NAGIOS_VER}.tar.gz"
fi
tar xzf "nagios-${NAGIOS_VER}.tar.gz"
cd "nagios-${NAGIOS_VER}"

# 3. Compile and Install Nagios Core Binaries and Web Interface
./configure --with-httpd-conf=/etc/apache2/sites-enabled
make all
sudo make install-groups-users
sudo usermod -a -G nagios www-data
sudo make install
sudo make install-daemoninit
sudo make install-commandmode
sudo make install-config
sudo make install-webconf

# 4. Enable Apache Modules & Configure Web User (nagiosadmin:nagiosadmin)
sudo a2enmod rewrite cgi
echo "Creating Nagios Web User: nagiosadmin (Password: nagiosadmin)"
sudo htpasswd -b -c /usr/local/nagios/etc/htpasswd.users nagiosadmin nagiosadmin

# 5. Download and Install Official Nagios Plugins
cd /tmp
PLUGINS_VER="2.4.11"
if [ ! -f "nagios-plugins-${PLUGINS_VER}.tar.gz" ]; then
    wget -O "nagios-plugins-${PLUGINS_VER}.tar.gz" "https://github.com/nagios-plugins/nagios-plugins/releases/download/release-${PLUGINS_VER}/nagios-plugins-${PLUGINS_VER}.tar.gz"
fi
tar xzf "nagios-plugins-${PLUGINS_VER}.tar.gz"
cd "nagios-plugins-${PLUGINS_VER}"
./configure --with-nagios-user=nagios --with-nagios-group=nagios
make
sudo make install

# 6. Copy Custom Project Checks into Nagios Plugins Directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEVOPS_DIR="$(dirname "$SCRIPT_DIR")"
echo "Copying custom project plugins from $DEVOPS_DIR/plugins/..."
sudo mkdir -p /usr/local/nagios/plugins
sudo cp "$DEVOPS_DIR"/plugins/*.sh /usr/local/nagios/plugins/
sudo chmod +x /usr/local/nagios/plugins/*.sh
sudo chown nagios:nagios /usr/local/nagios/plugins/*.sh

# 7. Verify Configuration & Start Services
echo "Validating Nagios configuration..."
sudo /usr/local/nagios/bin/nagios -v /usr/local/nagios/etc/nagios.cfg

sudo systemctl restart apache2
sudo systemctl restart nagios || sudo service nagios restart

echo "=== Nagios Core Installation Complete! ==="
echo "Access Nagios Web Interface at: http://localhost/nagios"
echo "Default Credentials: User: nagiosadmin | Pass: nagiosadmin"
