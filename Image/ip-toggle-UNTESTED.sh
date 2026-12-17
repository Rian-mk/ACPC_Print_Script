#!/bin/bash
# Usage: sudo ./toggle-ip.sh <last_octet>
# Example: sudo ./toggle-ip.sh 42

set -euo pipefail

LAST_OCTET=${1:-}
if [[ -z "$LAST_OCTET" || ! "$LAST_OCTET" =~ ^[0-9]+$ || "$LAST_OCTET" -lt 1 || "$LAST_OCTET" -gt 254 ]]; then
  echo "Usage: sudo $0 <1-254>"
  exit 1
fi

# Detect the main (non-loopback, up) interface
IFACE=$(ip -o link show | awk -F': ' '!/lo/ && /state UP/ {print $2; exit}')
if [ -z "$IFACE" ]; then
  echo "❌ No active interface found."
  exit 1
fi

echo "Detected interface: $IFACE"

# Check if dhclient is currently running for this interface
if pgrep -a dhclient | grep -q "$IFACE"; then
  MODE="dhcp"
else
  MODE="static"
fi

echo "Current mode: $MODE"

# Flush old addresses
sudo ip addr flush dev "$IFACE"

if [[ "$MODE" == "dhcp" ]]; then
  # Switch from DHCP → static
  IP="172.23.254.${LAST_OCTET}"
  echo "🔧 Switching $IFACE to static IP: $IP/23"
  sudo ip addr add "$IP/23" dev "$IFACE"
  sudo ip link set "$IFACE" up
  sudo ip route add default via 172.23.254.1 || true
  echo "✅ Set to static $IP"
else
  # Switch from static → DHCP
  echo "🔧 Switching $IFACE to DHCP"
  sudo dhclient -r "$IFACE" || true  # release old lease if any
  sudo dhclient "$IFACE"
  echo "✅ Set to DHCP"
fi

# Show current config
sleep 1
ip addr show "$IFACE" | grep "inet "
