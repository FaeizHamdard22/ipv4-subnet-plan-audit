# IPv4 subnet plan audit

Validate a campus or office VLAN addressing plan before configuring switches and routers. Checks overlapping networks, duplicate VLAN IDs, invalid gateways, noncanonical CIDRs and host capacity.

## Usage

Requires Python 3.9+ and no external packages.

    python3 subnet_audit.py examples/campus.csv
    python3 -m unittest -v

CSV columns: name, vlan, cidr, gateway, hosts. Host demand excludes the gateway; capacity reserves network, broadcast and one gateway address. This model assumes a single IPv4 LAN per VLAN in one routing domain, not VRFs or point-to-point /31 links.

Exit codes: 0 valid, 1 allocation issues, 2 unreadable or malformed input. No network traffic is generated.
