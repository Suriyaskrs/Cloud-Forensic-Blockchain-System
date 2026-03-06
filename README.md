# 🛡️ CloudForensic Chain

**Blockchain-Assisted Cloud Forensic Evidence System for Hospital Environments**

A tamper-proof digital forensic evidence management system that uses blockchain to guarantee evidence integrity and chain of custody. Designed for hospital cloud environments where security incident evidence must be preserved, verifiable, and immutable.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red?style=flat-square&logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat-square)

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [How It Works](#-how-it-works)
- [Tamper Simulation Demo](#-tamper-simulation-demo)
- [Supported Incident Types](#-supported-incident-types)
- [Consensus Mechanisms](#-consensus-mechanisms)
- [Getting Started](#-getting-started)
- [How to Use](#-how-to-use)
- [Project Structure](#-project-structure)
- [Security Design](#-security-design)
- [Future Scope](#-future-scope)
- [License](#-license)

---

## 🔍 Overview

In hospital cloud environments, digital evidence collected during security incidents — such as unauthorized logins, patient record tampering, or privilege escalation — can be silently altered or deleted by attackers or insiders. Traditional logging systems offer no cryptographic proof that evidence was not modified after collection.

**CloudForensic Chain** solves this by anchoring a SHA-256 fingerprint of every piece of forensic evidence onto an append-only blockchain ledger. Raw evidence is stored off-chain, while the blockchain acts as an immutable chain of custody. Any modification to stored evidence is immediately detectable through hash comparison.

---

## ✨ Features

### 🔒 Evidence Integrity
- Every piece of forensic evidence is hashed using **SHA-256** at the moment of collection
- The hash is permanently recorded on an **append-only blockchain** — it can never be edited or deleted
- Evidence tampering is automatically detected by recomputing and comparing hashes

### ⛓️ Blockchain Ledger
- Custom-built **permissioned blockchain** with genesis block, block linking, and full chain validation
- Each block stores: evidence hash, incident type, case ID, investigator ID, timestamp, previous block hash
- Visual block explorer with chronological chain view

### 🔧 Pluggable Consensus Mechanisms
- **Proof of Authority (PoA)** — trusted validators (hospital node, audit authority, regulator node)
- **Raft Consensus** — leader-elected, majority-commit simulation across 5 nodes
- **PBFT** — Byzantine fault tolerant consensus with 2f+1 quorum requirement
- Consensus is abstracted behind an interface — new algorithms can be added without changing core logic

### 📋 Log Simulation Module
- Generates realistic hospital cloud system logs for 5 security incident categories
- Simulates authentication servers, EHR access systems, database activity, and audit tools
- Automatic incident detection from generated logs using configurable thresholds

### 🕵️ Evidence Verification
- Verify any evidence by hash, by pasting JSON, or by selecting from the evidence store
- Visual result indicators: ✅ Verified / 🔴 Tampered
- Cross-checks off-chain storage integrity and blockchain record simultaneously

### 🧪 Tamper Simulation Demo
- Built-in interactive demo that proves tamper detection works end to end
- Select any blockchain-registered evidence, modify any field (description, user ID, incident type, timestamp, or case ID), and instantly see detection fire
- Side-by-side SHA-256 hash comparison between original and tampered versions
- Character-by-character hash diff with individual changed characters highlighted — demonstrates SHA-256's avalanche effect where even a single character change rewrites the entire 64-character hash
- Blockchain cross-check shows exactly why the tampered hash fails against the on-chain record
- Tampering is simulated **in memory only** — the actual stored evidence is never modified

### 📜 Forensic Audit Trail
- Every system action is logged chronologically with actor, timestamp, and severity level
- Filterable by log level (INFO, WARNING, CRITICAL)
- Searchable audit timeline for investigator accountability

### 🖥️ Security Dashboard
- Real-time metrics: total logs, incidents detected, evidence entries, blockchain blocks
- Incident frequency charts and blockchain growth visualization
- Live chain integrity status indicator

---

## 🔄 How It Works

The system follows a strict 7-step forensic pipeline:

```
1. Simulate Logs        →   Realistic cloud security logs generated
2. Incident Detection   →   Suspicious patterns identified from logs
3. Evidence Extraction  →   Relevant log entries extracted as structured evidence
4. SHA-256 Hashing      →   Cryptographic fingerprint generated from evidence
5. Off-Chain Storage    →   Raw evidence saved to secure file-based store
6. Blockchain Record    →   Evidence hash + metadata anchored on blockchain
7. Verification         →   Investigator verifies hash matches blockchain record
```

The blockchain and off-chain storage are kept separate by design. The blockchain only stores hashes — never raw data. This keeps the chain lightweight while still guaranteeing tamper detection.

---

## 🧪 Tamper Simulation Demo

This is the most powerful feature for demonstrating why blockchain-anchored hashing works. It is built into the **Verify Evidence → 🧪 Tamper Simulation** tab.

### What it demonstrates

SHA-256 is a deterministic one-way function. When evidence is first collected, its hash is computed and permanently locked on the blockchain. If anyone — an attacker, an insider, or an administrator — modifies even a single character of the stored evidence afterwards, the recomputed hash will be completely different and will no longer match the blockchain record. Tampering is mathematically impossible to hide.

### How to run the demo

1. First complete Steps 1 and 2 below (simulate a log and register it on the blockchain)
2. Navigate to **Verify Evidence** → click the **🧪 Tamper Simulation** tab
3. Select any registered evidence from the dropdown
4. Choose a field to tamper with — for example, change `description` to add `[MODIFIED by attacker]`
5. Click **Simulate Tampering & Detect**

### What you will see

| Output | What it means |
|---|---|
| 🚨 **TAMPERING DETECTED** banner | The recomputed hash does not match the blockchain record |
| Side-by-side hash comparison | Original hash (green) vs tampered hash (red) — completely different |
| Character diff | Individual changed characters highlighted — typically 55–63 out of 64 change |
| Field comparison | Exact before/after of the modified field |
| Blockchain cross-check | Shows the on-chain hash vs recomputed hash with a clear ❌ mismatch |

### Key insight for evaluators

In a real attack scenario, an attacker who modifies the evidence file would have no way to make the new hash match the one already locked on the blockchain — because SHA-256 is a one-way function. They cannot reverse-engineer the original evidence from the hash, and they cannot compute a modified evidence record that produces the same hash (collision resistance). This is the core security guarantee of the system.

---

## 🚨 Supported Incident Types

| Incident Type | Description | Evidence Collected |
|---|---|---|
| `UNAUTHORIZED_LOGIN` | 3+ failed login attempts from suspicious IPs | user ID, source IP, attempt count, timestamps |
| `PATIENT_RECORD_ACCESS` | Unauthorized access to EHR patient records | patient record ID, user ID, access type, role |
| `RECORD_MODIFICATION` | Suspicious edits to medical or billing records | old record hash, new record hash, field modified |
| `PRIVILEGE_ESCALATION` | Staff account escalated to admin role | previous role, new role, admin account involved |
| `LOG_DELETION` | Attempts to delete or overwrite audit logs | target log ID, deletion type, user ID |

---

## ⚙️ Consensus Mechanisms

| Mechanism | Nodes | Approval Rule | Best For |
|---|---|---|---|
| **Proof of Authority (PoA)** | hospital_node, audit_authority, regulator_node | Majority of trusted validators | Permissioned hospital networks |
| **Raft Consensus** | node_1 through node_5 | Leader election + majority commit | Enterprise distributed systems |
| **PBFT** | primary + 3 replicas | 2f+1 where f = max faulty nodes | Fault-tolerant environments |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/forensic-blockchain-system.git
cd forensic-blockchain-system

# Install dependencies
pip install -r requirements.txt
```

### Run the Application

```bash
streamlit run app.py
```

The application will open automatically at `http://localhost:8501`

---

## 📖 How to Use

### Step 1 — Simulate a Security Incident
Navigate to **Simulate Logs** in the sidebar. Select an incident type (e.g. Unauthorized Login), set the number of logs to generate, and click **Generate Logs & Detect Incident**. The system will generate realistic cloud logs, automatically detect the incident, extract structured evidence, and compute a SHA-256 hash.

### Step 2 — Register Evidence on Blockchain
Navigate to **Incidents**. You will see the detected incident listed as "Pending". Select a consensus mechanism (PoA, Raft, or PBFT), enter your investigator ID, and click **Register on Chain**. The system runs consensus validation and adds an immutable block to the ledger.

### Step 3 — View the Blockchain Ledger
Navigate to **Blockchain Ledger**. Switch between Card View and Table View to inspect blocks. Each block shows its evidence hash, previous hash, block hash, validators, and consensus mechanism used. The chain integrity status is shown at the top.

### Step 4 — Verify Evidence Integrity
Navigate to **Verify Evidence**. You can verify by pasting a SHA-256 hash, by uploading the evidence JSON, or by selecting from the stored evidence list. The system recomputes the hash and checks the blockchain record. A green ✅ means authentic; red 🔴 means tampered.

### Step 5 — Run the Tamper Simulation
Still on **Verify Evidence**, click the **🧪 Tamper Simulation** tab. Select a registered evidence record, pick any field to modify, type in a changed value, and click **Simulate Tampering & Detect**. You will see the 🚨 TAMPERING DETECTED banner, a full side-by-side hash comparison, and a character-level diff showing how many of the 64 hash characters changed — all from modifying just one field. This is the core proof-of-concept demonstration of the system.

### Step 6 — Review the Audit Trail
Navigate to **Audit Logs** to see every action taken in the system — log generation, incident detection, blockchain registration, and verification attempts — in a timestamped, filterable timeline.

---

## 📁 Project Structure

```
forensic-blockchain-system/
├── app.py                        # Main Streamlit entry point
├── requirements.txt              # Python dependencies
├── README.md
│
├── ui/                           # Streamlit page modules
│   ├── dashboard.py              # System overview & metrics
│   ├── simulate_logs.py          # Log simulation & incident detection
│   ├── incidents.py              # Incident management & chain registration
│   ├── blockchain_view.py        # Visual blockchain ledger explorer
│   ├── verify_evidence.py        # Evidence integrity verification
│   ├── audit_logs.py             # Forensic audit trail viewer
│   └── system_settings.py       # System configuration & admin controls
│
├── blockchain/                   # Blockchain core
│   ├── block.py                  # Immutable block data model
│   ├── blockchain.py             # Append-only ledger with chain validation
│   └── ledger_manager.py        # Singleton ledger access
│
├── consensus/                    # Pluggable consensus layer
│   ├── consensus_base.py         # Abstract base class (interface)
│   ├── proof_of_authority.py     # PoA — trusted validator consensus
│   ├── raft_consensus.py         # Raft — leader-based consensus simulation
│   └── pbft_consensus.py         # PBFT — Byzantine fault tolerant consensus
│
├── evidence/                     # Evidence handling
│   ├── evidence_model.py         # Evidence dataclass with serialization
│   ├── hashing_service.py        # SHA-256 hashing and verification
│   └── evidence_storage.py      # Append-only off-chain file store
│
├── logs/                         # Log simulation engine
│   ├── log_simulator.py          # Generates realistic hospital cloud logs
│   ├── incident_detector.py      # Detects incidents and extracts evidence
│   └── log_parser.py             # Normalizes and summarizes log entries
│
├── api/                          # High-level API orchestration layer
│   ├── incident_api.py           # Full forensic pipeline (Steps 1–6)
│   ├── blockchain_api.py         # Blockchain registration & validation
│   └── evidence_api.py           # Evidence retrieval & verification
│
├── services/                     # Business logic services
│   ├── incident_service.py       # Incident state persistence (JSON)
│   ├── blockchain_service.py     # Consensus execution + block creation
│   └── verification_service.py  # Hash recomputation & tamper detection
│
├── config/
│   └── system_config.py          # All system-wide constants and paths
│
├── utils/
│   ├── logger.py                 # Append-only audit log writer
│   └── helpers.py                # ID generation and utility functions
│
└── data/                         # Runtime data — auto-created, not in git
    ├── blockchain.json            # Persisted blockchain ledger
    ├── incidents.json             # Incident records
    ├── audit_log.json             # Audit trail entries
    └── evidence_store/            # Off-chain evidence files (one JSON per record)
```

---

## 🔐 Security Design

| Principle | Implementation |
|---|---|
| **Append-only storage** | Evidence files are never overwritten; blockchain blocks are never edited |
| **Cryptographic integrity** | SHA-256 hash computed at evidence creation time and anchored on-chain |
| **Chain linkage** | Each block stores the hash of the previous block — tampering one block breaks all subsequent blocks |
| **Off-chain separation** | Raw evidence never touches the blockchain — only its fingerprint does |
| **Tamper detection** | Verification recomputes the hash from stored evidence and compares against the on-chain record |
| **Audit accountability** | Every action (log generation, registration, verification) is written to an immutable audit trail |

---

## 🔭 Future Scope

The architecture is designed to be extended without modifying existing core logic:

- Integration with real cloud logging systems (AWS CloudTrail, Azure Monitor)
- Distributed blockchain nodes across multiple hospital sites
- Smart contract automation for automatic evidence registration
- Machine learning based anomaly detection replacing rule-based incident detection
- Database-backed evidence storage (PostgreSQL, MongoDB) replacing file system
- REST API layer for integration with third-party SIEM tools
- Role-based access control with authentication

---

## 🛠️ Tech Stack

- **Language:** Python 3.8+
- **UI Framework:** Streamlit
- **Charts:** Plotly
- **Data:** Pandas
- **Hashing:** SHA-256 (Python `hashlib` — no external crypto dependencies)
- **Storage:** File-based JSON (off-chain evidence store + blockchain ledger)

---

## 📄 License

This project is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙋 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

---

<div align="center">
Built for hospital cloud security — ensuring tamper-proof forensic evidence through blockchain integrity.
</div>