"""Validate IPv4 VLAN subnet allocations from a CSV plan."""
import argparse
import csv
import ipaddress
import sys

def validate(rows):
    findings, allocations, vlans = [], [], set()
    for line, row in enumerate(rows, 2):
        try:
            name = row["name"].strip()
            vlan = int(row["vlan"])
            if not name or not 1 <= vlan <= 4094:
                raise ValueError("invalid name or VLAN")
            network = ipaddress.IPv4Network(row["cidr"], strict=True)
            gateway = ipaddress.IPv4Address(row["gateway"])
            demand = int(row["hosts"])
            if demand < 0:
                raise ValueError("negative host demand")
            if network.prefixlen > 30:
                raise ValueError("LAN requires /30 or larger")
        except (ValueError, KeyError, AttributeError, TypeError) as exc:
            findings.append(f"line {line}: {exc}")
            continue
        if vlan in vlans:
            findings.append(f"{name}: duplicate VLAN {vlan}")
        vlans.add(vlan)
        if gateway not in network or gateway in (network.network_address, network.broadcast_address):
            findings.append(f"{name}: gateway is not a usable address")
        capacity = network.num_addresses - 3
        if demand > capacity:
            findings.append(f"{name}: demand {demand} exceeds capacity {capacity} after gateway reservation")
        for other_name, other in allocations:
            if network.overlaps(other):
                findings.append(f"{name}: overlaps {other_name} ({other})")
        allocations.append((name, network))
    return findings

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    args = parser.parse_args()
    try:
        with open(args.plan, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or not {"name","vlan","cidr","gateway","hosts"} <= set(reader.fieldnames):
                raise ValueError("missing required CSV columns")
            rows = list(reader)
            if not rows:
                raise ValueError("empty plan")
            findings = validate(rows)
    except (OSError, ValueError, csv.Error) as exc:
        print(exc, file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    print(f"{len(rows)} allocation(s), {len(findings)} issue(s)")
    return int(bool(findings))

if __name__ == "__main__":
    sys.exit(main())
