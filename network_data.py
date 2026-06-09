"""
network_data.py
===============
Real-world inspired network: Islamabad City Emergency & Cyber Infrastructure
Models actual city zones, hospitals, data centers, ISPs, and government nodes.

Scenario: An attacker (nation-state APT) tries to reach the National Database
Authority from an internet-facing compromised workstation. Defenders try to block.
"""

# ─────────────────────────────────────────────────────────────
#  NODE LABELS — Real Islamabad/Pakistan inspired infrastructure
# ─────────────────────────────────────────────────────────────
NODE_LABELS = {
    "N0":  "Compromised-ISP-Edge",       # Attacker entry point
    "N1":  "PTCL-Core-Router",
    "N2":  "Jazz-Backbone-Switch",
    "N3":  "COMSATS-University-Server",
    "N4":  "CUI-DMZ-Firewall",
    "N5":  "CUI-Internal-Web",
    "N6":  "FIA-Cyber-Wing-Gateway",
    "N7":  "MOI-Govt-Network",
    "N8":  "NTC-Exchange",
    "N9":  "NADRA-Proxy",               # Intermediate
    "N10": "NADRA-DB-Server",           # GOAL — National Database Authority
    "N11": "PTA-Regulation-Node",
    "N12": "Cloudflare-CDN-Pakistan",
    "N13": "AWS-AP-South-Load-Balancer",
}

# ─────────────────────────────────────────────────────────────
#  NODE POSITIONS (x, y) for heuristic calculations
#  Roughly maps to geographic layout of Islamabad zones
# ─────────────────────────────────────────────────────────────
NODE_POSITIONS = {
    "N0":  (0.0,  5.0),
    "N1":  (1.5,  7.0),
    "N2":  (1.5,  3.0),
    "N3":  (3.0,  8.0),
    "N4":  (3.5,  6.0),
    "N5":  (4.5,  7.5),
    "N6":  (5.0,  5.0),
    "N7":  (6.0,  6.5),
    "N8":  (2.5,  2.0),
    "N9":  (7.0,  5.5),
    "N10": (9.0,  5.0),   # GOAL
    "N11": (4.0,  1.5),
    "N12": (6.5,  3.0),
    "N13": (8.0,  2.5),
}

# ─────────────────────────────────────────────────────────────
#  GRAPH  — adjacency: node -> {neighbor: {weight, type, vuln}}
#  weight = attack difficulty / traversal cost (1=easy, 10=hard)
#  vuln   = vulnerability score for real-world context
# ─────────────────────────────────────────────────────────────
GRAPH = {
    "N0": {
        "N1": {"weight": 3, "type": "fiber", "vuln": "CVE-2023-1234"},
        "N2": {"weight": 2, "type": "fiber", "vuln": "unpatched-BGP"},
    },
    "N1": {
        "N0": {"weight": 3, "type": "fiber", "vuln": "CVE-2023-1234"},
        "N3": {"weight": 4, "type": "optical", "vuln": "default-creds"},
        "N4": {"weight": 5, "type": "vpn", "vuln": "SSL-bypass"},
        "N8": {"weight": 6, "type": "fiber", "vuln": "SNMP-public"},
    },
    "N2": {
        "N0": {"weight": 2, "type": "fiber", "vuln": "unpatched-BGP"},
        "N8": {"weight": 3, "type": "fiber", "vuln": "Telnet-open"},
        "N11":{"weight": 4, "type": "optical","vuln": "SSH-weak-key"},
    },
    "N3": {
        "N1": {"weight": 4, "type": "optical", "vuln": "default-creds"},
        "N4": {"weight": 2, "type": "lan", "vuln": "open-RDP"},
        "N5": {"weight": 5, "type": "lan", "vuln": "XSS"},
    },
    "N4": {
        "N1": {"weight": 5, "type": "vpn",    "vuln": "SSL-bypass"},
        "N3": {"weight": 2, "type": "lan",    "vuln": "open-RDP"},
        "N5": {"weight": 3, "type": "lan",    "vuln": "firewall-misconfig"},
        "N6": {"weight": 7, "type": "ipsec",  "vuln": "IKE-downgrade"},
    },
    "N5": {
        "N3": {"weight": 5, "type": "lan",   "vuln": "XSS"},
        "N4": {"weight": 3, "type": "lan",   "vuln": "firewall-misconfig"},
        "N7": {"weight": 6, "type": "wan",   "vuln": "SQL-injection"},
    },
    "N6": {
        "N4": {"weight": 7, "type": "ipsec", "vuln": "IKE-downgrade"},
        "N7": {"weight": 4, "type": "gov-net","vuln": "privilege-escalation"},
        "N9": {"weight": 5, "type": "gov-net","vuln": "lateral-movement"},
    },
    "N7": {
        "N5": {"weight": 6, "type": "wan",    "vuln": "SQL-injection"},
        "N6": {"weight": 4, "type": "gov-net","vuln": "privilege-escalation"},
        "N9": {"weight": 3, "type": "gov-net","vuln": "pass-the-hash"},
    },
    "N8": {
        "N1": {"weight": 6, "type": "fiber",  "vuln": "SNMP-public"},
        "N2": {"weight": 3, "type": "fiber",  "vuln": "Telnet-open"},
        "N11":{"weight": 5, "type": "optical","vuln": "BGP-hijack"},
        "N12":{"weight": 4, "type": "cdn",    "vuln": "cache-poisoning"},
    },
    "N9": {
        "N6":  {"weight": 5, "type": "gov-net","vuln": "lateral-movement"},
        "N7":  {"weight": 3, "type": "gov-net","vuln": "pass-the-hash"},
        "N10": {"weight": 4, "type": "db-link","vuln": "DB-credential-stuffing"},
    },
    "N10": {
        "N9":  {"weight": 4, "type": "db-link","vuln": "DB-credential-stuffing"},
        "N13": {"weight": 8, "type": "cloud",  "vuln": "cloud-misconfiguration"},
    },
    "N11": {
        "N2":  {"weight": 4, "type": "optical","vuln": "SSH-weak-key"},
        "N8":  {"weight": 5, "type": "optical","vuln": "BGP-hijack"},
        "N12": {"weight": 3, "type": "cdn",    "vuln": "DNS-spoofing"},
    },
    "N12": {
        "N8":  {"weight": 4, "type": "cdn",  "vuln": "cache-poisoning"},
        "N11": {"weight": 3, "type": "cdn",  "vuln": "DNS-spoofing"},
        "N13": {"weight": 2, "type": "cloud","vuln": "SSRF"},
    },
    "N13": {
        "N12": {"weight": 2, "type": "cloud", "vuln": "SSRF"},
        "N10": {"weight": 8, "type": "cloud", "vuln": "cloud-misconfiguration"},
    },
}

START_NODE = "N0"   # Compromised ISP edge router
GOAL_NODE  = "N10"  # NADRA DB Server (National Database Authority)

SCENARIO_TITLE = "APT Attack Path Simulation — Islamabad Cyber Infrastructure"
SCENARIO_DESC  = (
    "An Advanced Persistent Threat (APT) group has compromised an ISP edge "
    "router in Islamabad. Their objective is to laterally move through Pakistan's "
    "national cyber infrastructure to breach the NADRA National Database. "
    "AI search algorithms simulate multiple attack paths; defenders use Minimax "
    "to predict and block optimal attacker moves."
)
