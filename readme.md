# ORBIT: Futuristic AI-Native Hotel Operating System (OrbitOS)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Django](https://img.shields.io/badge/Django-5.2-green.svg)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![AI-Native OS](https://img.shields.io/badge/Architecture-Level%204.0%20Autonomous-purple.svg)](https://github.com/)

**ORBIT** (OrbitOS) is a next-generation, AI-Native Hotel Operating System engineered to unify PMS, CRS, AI Agent Orchestration, Semantic Knowledge Graphs, Real-Time IoT Telemetry, Dynamic Revenue Management, F&B Commerce, Banquets & Events, Loyalty Ledgers, and Multi-Channel Distribution into a cohesive, high-performance platform.

---

## 🌟 Core Pillars & Capabilities

### 1. AI Agent Orchestrator & 10 Domain Autonomous Agents
- **AI Reception Agent:** 24/7 conversational multi-lingual concierge across Web Chat, WhatsApp, SMS, and Voice. Handles live availability, instant booking, and policy FAQs.
- **AI Revenue Agent:** 3-mode autonomous dynamic pricing (Advisory, Controlled Automation, Full Autonomous) optimizing RevPAR yield against demand pace and comp-sets.
- **AI Housekeeping Agent:** ML-driven turnover duration predictions and proximity-balanced maid routing.
- **AI Maintenance Agent:** Predictive IoT failure diagnostics on HVAC, plumbing, smart locks, and generators.
- **AI Operations Manager:** Daily morning operational executive briefings and cross-department bottleneck resolution.
- **AI Finance, Sales, Marketing, Procurement & Reputation Agents:** Complete end-to-end digital workforce augmentation.

### 2. Interchangeable Multi-Model AI Provider Kernel
- **Zero-Friction Provider Swapping:** Hot-swap between **Google Gemini**, **Anthropic Claude**, **OpenAI**, **OpenCode / DeepSeek**, and **Local Ollama** via UI or configuration without touching core process flows.
- **Dynamic Model Routing:** Assign lightweight fast models to high-throughput tasks (e.g. Gemini 1.5 Flash for Reception) and heavy reasoning models to complex analytics (e.g. Claude 3.5 Sonnet / o1 for Revenue and Finance).
- **Extensible Plugin Registry:** Register future LLM providers (Mistral, Cohere, Groq, Bedrock) with a simple single-class provider adapter.

### 3. Semantic Hospitality Knowledge Graph
- Multi-hop semantic graph connecting `Guests` $\leftrightarrow$ `Stays` $\leftrightarrow$ `Rooms` $\leftrightarrow$ `Assets` $\leftrightarrow$ `Staff` $\leftrightarrow$ `Tasks` $\leftrightarrow$ `Revenue`.
- Real-time interactive canvas visualizer with live entity relationship inspection.

### 3. Human-in-the-Loop 5-Level Governance & Immutable Audit Trail
- **Level 1 (Inform) &rarr; Level 2 (Recommend) &rarr; Level 3 (Draft) &rarr; Level 4 (Approval Required) &rarr; Level 5 (Autonomous).**
- Comprehensive audit trail recording every trigger event, reasoning summary, approver, and financial outcome.

### 4. Smart Hotel IoT Telemetry & Sustainability Intelligence
- Smart lock and sensor monitoring with real-time temperature, power, and vibration feeds.
- 1-click Eco-Mode power optimization for checkout rooms and daily carbon footprint analytics.

### 5. F&B Commerce, Banqueting & Direct Distribution
- **F&B POS:** Dining room floorplan, occupied indicators, and 1-click room folio billing.
- **Events & Conferences:** Banquet Event Orders (BEOs), catering estimates, and venue scheduling.
- **Loyalty Program:** Multi-tier ledger (Bronze, Silver, Gold, Platinum) with churn risk intelligence.
- **Channel Manager:** 2-way rate and inventory sync for Booking.com, Expedia, Airbnb, and GDS networks.
- **Direct Booking Engine:** Responsive guest booking portal with dynamic packages and promo codes.

---

## 🚀 Quick Start Guide

### 1. Requirements
- Python 3.10+
- Django 5.x

### 2. Setup & Seeding
```bash
# Clone or navigate to the hotelhub directory
cd hotelhub

# Apply all database migrations
python3 manage.py migrate

# Seed the full enterprise AI-native ecosystem (agents, IoT, F&B, channels, rate plans)
python3 manage.py seed_enterprise_ai_data

# Run the full test suite
python3 manage.py test

# Start the development server
python3 manage.py runserver 0.0.0.0:8000
```

### 3. Default Demo Credentials
- **Admin Portal / Staff Access:**
  - **Username:** `admin` | **Password:** `admin123`
- **Staff Accounts (password for all is `password123`):**
  - `manager` (Sarah Jenkins - Hotel General Manager)
  - `reception1` (David Miller - Front Desk)
  - `cleaner1` (Maria Garcia - Housekeeping)
  - `tech1` (James Wilson - Engineering)

---

## 🗺️ Application URL Map

| Path | Description |
|---|---|
| `/` | Operational Management Dashboard |
| `/ai/command-center/` | **AI Operations Command Center & 10-Agent Grid** |
| `/ai/receptionist/` | **24/7 Conversational AI Guest Concierge** |
| `/ai/revenue/` | **3-Mode Autonomous Revenue Management (RMS)** |
| `/ai/knowledge-graph/` | **Semantic Hospitality Knowledge Graph Explorer** |
| `/ai/conversational-bi/` | **Natural Language Business Intelligence & Q&A** |
| `/ai/audit-trail/` | **5-Level AI Governance Audit Log** |
| `/ai/configurations/`| **Interchangeable AI Model Providers (Gemini, Claude, GPT, Ollama)** |
| `/dining/` | **F&B Restaurant POS & Room Folio Billing** |
| `/events/` | **Events & Banquet Event Orders (BEO)** |
| `/loyalty/` | **Loyalty Program Ledger & Churn Risk** |
| `/guests/<id>/360/` | **Guest 360° Intelligence & Stay History** |
| `/iot/` | **Smart Hotel IoT Telemetry & Eco-Mode** |
| `/distribution/channels/`| **2-Way OTA Channel Manager & Rate Parity** |
| `/book/` | **Public Direct Guest Booking Engine** |
| `/tasks/` | **Central Cross-Department Task Engine** |
| `/inventory/` | **Par Stock Inventory & Procurement** |
| `/night-audit/` | **Automated Night Audit Ledger Closing** |
| `/mobile/staff/` | **Housekeeping & Maintenance Mobile PWA** |
| `/mobile/manager/` | **Executive Manager Mobile PWA** |

---

## License
Licensed under the [MIT License](LICENSE).

