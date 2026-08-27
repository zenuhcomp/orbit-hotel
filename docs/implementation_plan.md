# ORBIT: AI-Native Hotel Operating System (OrbitOS) — Architectural Implementation Plan

## Executive Architecture Overview

**ORBIT (OrbitOS)** is an enterprise-grade, **Level 4.0 Autonomous AI-Native Hotel Operating System** engineered to unify PMS, CRS, 10-Agent Autonomous Orchestration, Semantic Knowledge Graphs, Real-Time IoT Telemetry, Dynamic Revenue Management, F&B Commerce, Banquets & Events, Loyalty Ledgers, and Multi-Channel Distribution.

---

## 🏛️ 6-Layer Modular Architecture

```mermaid
graph TD
    subgraph Layer 1: Experience Layer
        WebUI[Enterprise Web UI & Decluttered Mega-Menus]
        StaffPWA[Staff Mobile PWA]
        ManagerPWA[GM Mobile Executive Hub]
        DirectEngine[Direct Guest Booking Engine]
    end

    subgraph Layer 2: Hotel Operating Platform
        PMS[Front Desk & Stay Lifecycle]
        Rooms[Room Fleet & Visual Floor Grid]
        Tasks[Central Cross-Dept Task Bus & SLAs]
        Inventory[Par Stock & Automated POs]
        NightAudit[Automated Day-End Night Audit]
    end

    subgraph Layer 3: AI Ecosystem & Digital Workforce
        AIAgents[10 Specialized Domain Agents with LangGraph-Style Playbooks]
        AgentRuntime[ReAct Reasoning, Tool Calling & Playbook Kernel]
        ProviderKernel[Interchangeable LLM Provider Kernel: Gemini, Claude, GPT, DeepSeek, Ollama]
        BriefingEngine[Morning Executive Briefing Generator]
        PolicyEngine[5-Level Autonomy Governance Matrix]
    end

    subgraph Layer 4: Hospitality Commerce & Distribution
        FNB[Restaurant Floorplan Table POS & Room Folio Billing]
        Events[Banquets & Event Spaces / BEOs]
        Loyalty[Multi-Tier Loyalty & Churn Risk Ledger]
        Channels[2-Way OTA Channel Manager & Rate Parity]
    end

    subgraph Layer 5: Knowledge Graph & Telemetry
        KG[Semantic Hospitality Knowledge Graph]
        Guest360[Guest 360° CRM & Stay History Traversal]
        IoT[Smart Building Telemetry & 1-Click Eco-Mode]
    end

    subgraph Layer 6: Enterprise Foundation
        MultiGroup[HotelGroup & Property Multi-Tenant Core]
        DynamicPricing[DynamicRatePlan Yield Engine]
        Security[Dual-Auth Email/Phone & Immutable AIAuditLog]
    end

    Layer 1 --> Layer 2
    Layer 1 --> Layer 3
    Layer 2 --> Layer 5
    Layer 3 --> Layer 5
    Layer 4 --> Layer 2
    Layer 5 --> Layer 6
```

---

## 🤖 The 10 Specialized AI Agents & Playbooks

All 10 domain agents execute via stateful, graph-based playbooks with standard tool-calling and governance hooks:

$$\text{State Context} \longrightarrow \text{Intent & Analytics} \longrightarrow \text{Policy Verification (L1--L5)} \longrightarrow \text{Action Execution} \longrightarrow \text{Immutable AIAuditLog}$$

1. **AI Reception Concierge (`RECEPTION`):** 24/7 multi-lingual conversational concierge. Queries live room availability, amenities, and policies via ReAct tool calling; converts direct bookings.
2. **AI Revenue Optimizer (`REVENUE`):** 3-mode autonomous dynamic pricing (Advisory, Controlled Automation, Autonomous) computing demand velocity and generating `DynamicRatePlan` overrides.
3. **AI Housekeeping Turnaround (`HOUSEKEEPING`):** Predicts cleaning durations by room category and VIP status; optimizes maid routes by floor proximity.
4. **AI Maintenance Diagnostics (`MAINTENANCE`):** Predictive IoT telemetry monitoring to identify early HVAC/plumbing degradation and trigger preventative work orders.
5. **AI Operations Manager (`OPS_MANAGER`):** Synthesizes cross-departmental telemetry into the daily morning operational executive briefing with 1-click decision dispatch.
6. **AI Finance Auditor (`FINANCE`):** Audits open guest folios, verifies F&B POS billing vs room charges, and flags overdue balances for 1-click express checkout settlement.
7. **AI Marketing Optimizer (`MARKETING`):** Analyzes direct booking drop-off funnels and generates personalized recovery incentives (promo codes & dynamic packages).
8. **AI Procurement Specialist (`PROCUREMENT`):** Tracks par stock depletion against forward 14-day occupancy and auto-drafts vendor Purchase Orders.
9. **AI Reputation Guardian (`REPUTATION`):** Analyzes multi-channel review sentiment (Google, TripAdvisor) and drafts context-aware executive responses.
10. **AI Sales & RFP Specialist (`SALES`):** Scores event RFP inquiries, evaluates banquet hall space yield, and formulates Banquet Event Orders (BEOs).

---

## 🔌 Interchangeable Multi-Provider Architecture

The AI layer decouples agent reasoning from underlying LLM vendors via `LLMProviderRegistry`:

```mermaid
classDiagram
    class BaseLLMProvider {
        <<abstract>>
        +model_name: str
        +api_key: str
        +api_endpoint: str
        +generate_chat(messages, tools, system_prompt) LLMResponse
        +test_connection() tuple[bool, str]
    }

    class GeminiProvider {
        +generate_chat()
        +test_connection()
    }
    class AnthropicProvider {
        +generate_chat()
        +test_connection()
    }
    class OpenAIProvider {
        +generate_chat()
        +test_connection()
    }
    class OpenCodeProvider {
        +generate_chat()
        +test_connection()
    }
    class OllamaProvider {
        +generate_chat()
        +test_connection()
    }

    BaseLLMProvider <|-- GeminiProvider
    BaseLLMProvider <|-- AnthropicProvider
    BaseLLMProvider <|-- OpenAIProvider
    BaseLLMProvider <|-- OpenCodeProvider
    BaseLLMProvider <|-- OllamaProvider

    class LLMProviderRegistry {
        +register_provider(type_name, class)
        +get_active_default_provider()
        +get_agent_provider(agent)
    }

    LLMProviderRegistry ..> BaseLLMProvider
```

---

## 🛡️ 5-Level Autonomy Governance Policy Matrix

| Autonomy Level | Description | Execution Mechanism | Audit Trail Status |
|---|---|---|---|
| **Level 1: Inform** | Passive operational insights | Aggregates data into executive dashboard feeds | `INFORMATIONAL` |
| **Level 2: Recommend** | Advisory suggestions | Proposes actionable recommendations | `RECOMMENDED` |
| **Level 3: Draft** | Prepares drafts for review | Prepares purchase orders, rate plans, or responses | `DRAFTED` |
| **Level 4: Approval Required** | High-impact actions requiring human confirmation | Placed into GM 1-click Approval Queue | `PENDING_APPROVAL` &rarr; `APPROVED` / `REJECTED` |
| **Level 5: Autonomous Execution** | Routine, pre-authorized workflows | Executes immediately via database ORM & APIs | `EXECUTED_AUTONOMOUSLY` |

---

## 📦 Installed Django Applications & Core Models

- **`core_enterprise`**: `HotelGroup`, `Property`, `ClusterOrWing`, `DynamicRatePlan`, `PropertyFacility`.
- **`ai_engine`**: `AIProviderConfig`, `AIAgent`, `AIAuditLog`, `AIPolicyRule`, `ConversationSession`, `AgentMessage`, `HospitalityKnowledgeGraph`, `AIAgentRuntime`.
- **`hospitality`**: `LoyaltyAccount`, `LoyaltyTransaction`, `RestaurantTable`, `MenuItem`, `DiningOrder`, `EventSpace`, `EventBooking`, `GuestPreference`.
- **`iot_telemetry`**: `SmartAsset`, `TelemetryEvent`, `EnergyConsumptionLog`.
- **`distribution`**: `ChannelConnector`, `ChannelSyncLog`, `PromoCode`.
- **`operations`**: `HousekeepingTask`, `MaintenanceTicket`, `Service`, `Invoice`, `Payment`, `CentralTask`, `Supplier`, `InventoryItem`, `PurchaseOrder`, `NightAuditLog`.
- **`room`**: `Floor`, `Amenity`, `RoomType`, `Room`.
- **`guest`**: `Guest`.
- **`main`**: `Reservation`, `CheckIn`, `CheckOut`.
- **`accounts`**: `EmailOrUsernameModelBackend` (supports phone `+254700000000` & email `admin@nitume.com`).
