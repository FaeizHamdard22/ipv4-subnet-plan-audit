import unittest
from subnet_audit import validate

def row(**changes):
    return dict(name="staff", vlan="10", cidr="10.0.0.0/24", gateway="10.0.0.1", hosts="100", **{}) | changes

class PlanTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate([row()]), [])
    def test_overlap(self):
        self.assertTrue(any("overlaps" in x for x in validate([row(),row(name="guest",vlan="20",cidr="10.0.0.128/25",gateway="10.0.0.129")])))
    def test_duplicate_vlan(self):
        self.assertTrue(any("duplicate" in x for x in validate([row(),row(cidr="10.1.0.0/24",gateway="10.1.0.1")])))
    def test_gateway(self):
        self.assertTrue(any("gateway" in x for x in validate([row(gateway="10.0.0.255")])))
    def test_capacity(self):
        self.assertTrue(any("capacity" in x for x in validate([row(hosts="254")])))
    def test_host_bits(self):
        self.assertTrue(validate([row(cidr="10.0.0.1/24")]))
    def test_bad_vlan(self):
        self.assertTrue(validate([row(vlan="4095")]))
    def test_small_lan(self):
        self.assertTrue(validate([row(cidr="10.0.0.0/31")]))
