# ORBIT (OrbitOS) — Operational Walkthrough & Verification Guide

## Executive Summary

**ORBIT (OrbitOS)** is an **Enterprise-Grade AI-Native Hotel Operating System** unifying PMS, CRS, 10-Agent Autonomous Orchestration, Semantic Knowledge Graphs, Real-Time IoT Telemetry, Dynamic Revenue Management, F&B Commerce, Banquets & Events, Loyalty Ledgers, and Multi-Channel Distribution.

This walkthrough outlines the verified workspaces, automated test execution, 10-agent playbook verification, and operational guidelines for hotel general managers, front office, revenue, and IT teams.

---

## 🌟 Key Workspaces & Operational Walkthrough

### 1. Decluttered Enterprise Navigation (`base.html`)
- **Brand & Active Property Breadcrumb:** `[ 🛰️ ORBIT ]  /  [ 🟢 Grand Horizon Resort & Spa ]`.
- **4 Concise Functional Hubs:**
  - **Operations:** Operations Desk, Reservations, Central Task Bus, Room Fleet, Housekeeping, Engineering.
  - **AI:** Command Center, AI Reception Concierge, Dynamic Revenue (RMS), Knowledge Graph, Conversational BI, Model Providers & Routing, Governance Audit Trail.
  - **Commerce:** Guest CRM & 360° Profiles, Loyalty Program, Add-on Services, Restaurant Table POS, Banqueting & Events, Invoices & Billing.
  - **Distribution:** 2-Way Channel Manager, Direct Booking Engine, Night Audit, IoT Telemetry & Eco-Mode, Inventory & Par Stock, Guest Inquiries.
- **Compact Live Telemetry:** `🟢 AI Active` radar badge.
- **Dual-Credential Sign-in:** Sign in with Phone (`+254700000000`) or Email (`admin@nitume.com`).

### 2. AI Operations Command Center (`/ai/command-center/`)
- Real-time operational status and metrics across all 10 domain agents.
- Automated **Morning Executive Briefing** synthesizing arrivals, departures, occupancy pace, and maintenance alerts.
- **1-Click Human-in-the-Loop Approval Queue** for Level 4 high-impact AI recommendations.
- **1-Click "▶ Run Playbook" Dispatch Buttons** for on-demand execution of each domain agent.

### 3. Interchangeable AI Model Providers & Routing (`/ai/configurations/`)
- Hot-swap between **Google Gemini**, **Anthropic Claude**, **OpenAI**, **OpenCode / DeepSeek**, and **Local Ollama**.
- Set the global active default model or assign specialized models per agent (e.g. lightweight Gemini Flash for Reception, deep reasoning Claude 3.5 Sonnet / o1 for Revenue and Finance).
- Dynamic provider registry allowing registration of future models without modifying process flows or tool integrations.

### 4. Conversational AI Concierge (`/ai/receptionist/`)
- Multi-lingual guest-facing web concierge.
- Connected to live Django ORM via ReAct tool calling to query room availability, room amenities, and prices in real time.

### 5. 3-Mode Autonomous Dynamic Revenue Management (`/ai/revenue/`)
- Supports **Advisory Mode**, **Controlled Automation**, and **Full Autonomous** dynamic pricing.
- Scans current occupancy pacing, forward booking velocity, and automatically generates `DynamicRatePlan` overrides.

### 6. Semantic Hospitality Knowledge Graph (`/ai/knowledge-graph/`)
- Interactive canvas network visualizer mapping multi-hop relationships between guests, stays, rooms, IoT assets, staff, and tasks.
- Supports single-guest 360° sub-graph extraction (`/guests/<id>/360/`).

### 7. F&B Restaurant Table POS & Room Folio Billing (`/dining/`)
- Visual table management grid indicating occupied vs available dining tables.
- 1-click room folio billing charging restaurant orders directly to active guest stay folios.

### 8. Smart Hotel IoT Telemetry & Eco-Mode (`/iot/`)
- Real-time asset health monitoring for HVAC units, smart locks, water meters, and elevators.
- 1-click Eco-Mode toggle for unoccupied or cleaned rooms to reduce energy consumption and track carbon emissions.

### 9. 2-Way OTA Channel Manager (`/distribution/channels/`)
- Synchronizes rates, inventory pools, and restrictions with Booking.com, Expedia, Airbnb, and GDS networks.
- Real-time Multi-Channel Rate Parity Monitor verifying price integrity.

### 10. Public Direct Guest Booking Engine (`/book/`)
- High-converting direct booking engine offering best-rate guarantees, promo code discounts, and instant room reservations.

### 11. Automated Day-End Night Audit Engine (`/night-audit/`)
- Automatically reconciles daily room revenues, F&B charges, taxes, and occupancy closeout.
- Generates immutable financial balance logs with zero discrepancy verification.

### 12. Mobile-First Staff & GM PWAs (`/mobile/staff/` & `/mobile/manager/`)
- **Staff PWA:** Housekeeping room clean queues with 1-click turnaround completion and maintenance repair tickets.
- **GM Mobile Hub:** Real-time occupancy pulse and mobile 1-click AI approval queue.

---

## 🧪 Verification & Automated Testing

### Automated Test Suite Execution
```bash
python3 manage.py test
```

**Output:**
```
Found 20 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
....................
----------------------------------------------------------------------
Ran 20 tests in 42.472s

OK
Destroying test database for alias 'default'...
```

**Test Coverage Summary:**
1. Dual-Channel Authentication (Phone `+254700000000` & Email `admin@nitume.com`).
2. Execution of all 10 Domain AI Agent Playbooks (Reception, Revenue, Housekeeping, Maintenance, Finance, Sales, Marketing, Procurement, Reputation, Ops Manager).
3. 1-Click Playbook Dispatch Endpoints (`/ai/agent/<type>/dispatch/`).
4. Interchangeable LLM Provider Registry (Gemini, Claude, OpenAI, OpenCode, Ollama).
5. Dynamic AI Provider Switching without process flow disruption.
6. Room Effective Pricing with add-on Amenities.
7. Reservation Length-of-Stay & Total Calculation.
8. Date Overlap Conflict Detection & Anti-Double Booking.
9. Front Desk Check-in Keycard Allocation.
10. Check-out Automated Housekeeping Dispatch.
11. Folio Recalculation & Multi-Method Payment Ledger.
12. Conversational AI Concierge Tool Execution.
13. Dynamic Revenue RMS Yield Calculations.
14. Semantic Knowledge Graph Multi-Hop Traversal.
15. Loyalty Program Points Accrual & Automated Tier Promotions.
16. Restaurant POS Direct Room Billing.
17. Automated Night Audit Day-End Closeout.
18. HTTP 200 checks across all 18 primary endpoints.
