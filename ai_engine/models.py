from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
import uuid


class AIProviderConfig(models.Model):
    PROVIDER_TYPE_CHOICES = [
        ('GEMINI', 'Google Gemini (Gemini 2.0 / 1.5 Pro / Flash)'),
        ('ANTHROPIC', 'Anthropic Claude (Claude 3.5 Sonnet / Opus / Haiku)'),
        ('OPENAI', 'OpenAI (GPT-4o / GPT-4o-mini / o1 / o3)'),
        ('OPENCODE', 'OpenCode / DeepSeek / Custom OSS Endpoints'),
        ('OLLAMA', 'Ollama (Local Private Self-Hosted LLMs)'),
        ('CUSTOM', 'Custom OpenAI-Compatible API / Proxy Gateway'),
    ]

    name = models.CharField(max_length=100, help_text="e.g. Google Gemini 1.5 Flash (Production)")
    provider_type = models.CharField(max_length=30, choices=PROVIDER_TYPE_CHOICES, default='GEMINI')
    model_name = models.CharField(max_length=100, default='gemini-1.5-flash', help_text="e.g. gemini-1.5-flash, claude-3-5-sonnet-20241022, gpt-4o, llama3.1:8b")
    api_key = models.CharField(max_length=255, blank=True, default='', help_text="Optional API Key (or loaded from environment variables)")
    api_endpoint = models.CharField(max_length=255, blank=True, default='', help_text="e.g. http://localhost:11434 for Ollama, https://api.openai.com/v1")
    temperature = models.FloatField(default=0.7)
    max_tokens = models.PositiveIntegerField(default=2048)
    is_active_default = models.BooleanField(default=False, help_text="Set as the global default AI provider for all domain agents")
    is_enabled = models.BooleanField(default=True)
    extra_config = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_active_default', 'name']
        verbose_name = 'AI Provider Configuration'
        verbose_name_plural = 'AI Provider Configurations'

    def __str__(self):
        default_tag = " [ACTIVE DEFAULT]" if self.is_active_default else ""
        return f"{self.name} ({self.get_provider_type_display()}) - {self.model_name}{default_tag}"

    def save(self, *args, **kwargs):
        if self.is_active_default:
            AIProviderConfig.objects.exclude(id=self.id).update(is_active_default=False)
        super().save(*args, **kwargs)


class AIAgent(models.Model):
    AGENT_TYPE_CHOICES = [
        ('RECEPTION', 'AI Reception Agent (Guest Concierge & Booking)'),
        ('REVENUE', 'AI Revenue Agent (Dynamic Pricing & Demand Optimization)'),
        ('HOUSEKEEPING', 'AI Housekeeping Agent (Turnaround & Route Optimization)'),
        ('MAINTENANCE', 'AI Maintenance Agent (Predictive & IoT Diagnostics)'),
        ('FINANCE', 'AI Finance Agent (Folio Audit & Cash Flow Intelligence)'),
        ('SALES', 'AI Sales & Events Agent (RFP & Banquet Planner)'),
        ('MARKETING', 'AI Marketing Agent (Direct Booking & Abandonment Recovery)'),
        ('PROCUREMENT', 'AI Procurement Agent (Inventory & Reorder Forecasting)'),
        ('REPUTATION', 'AI Reputation Agent (Sentiment & Review Intelligence)'),
        ('OPS_MANAGER', 'AI Operations Manager (Executive Command & Orchestration)'),
    ]

    AUTONOMY_LEVELS = [
        (1, 'Level 1: Inform / Passive Operational Insights'),
        (2, 'Level 2: Recommend / Suggestions for Human Execution'),
        (3, 'Level 3: Draft / Prepares Orders & Messages for Dispatch'),
        (4, 'Level 4: Execute with Human Approval / 1-Click Authorization'),
        (5, 'Level 5: Full Autonomous Execution / Closed-Loop Action'),
    ]

    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='ai_agents', null=True, blank=True)
    provider = models.ForeignKey(AIProviderConfig, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_agents', help_text="Specific provider override. If blank, inherits the global active default provider.")
    agent_type = models.CharField(max_length=30, choices=AGENT_TYPE_CHOICES)
    display_name = models.CharField(max_length=100, blank=True, default='')
    is_enabled = models.BooleanField(default=True)
    autonomy_level = models.PositiveSmallIntegerField(choices=AUTONOMY_LEVELS, default=3)
    system_prompt = models.TextField(blank=True, default='')
    temperature = models.FloatField(default=0.2)
    max_daily_budget_cents = models.PositiveIntegerField(default=5000)
    total_actions_count = models.PositiveIntegerField(default=0)
    success_rate_percent = models.FloatField(default=99.2)
    last_active_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['agent_type']
        verbose_name = 'AI Agent'
        verbose_name_plural = 'AI Agents'

    def __str__(self):
        prop_str = f" - {self.property.name}" if self.property else " [Global]"
        return f"{self.get_agent_type_display()}{prop_str} (L{self.autonomy_level})"

    def save(self, *args, **kwargs):
        if not self.display_name:
            self.display_name = dict(self.AGENT_TYPE_CHOICES).get(self.agent_type, self.agent_type)
        super().save(*args, **kwargs)


class AIAuditLog(models.Model):
    STATUS_CHOICES = [
        ('RECOMMENDED', 'Recommendation Generated'),
        ('PENDING_APPROVAL', 'Pending Staff Approval'),
        ('APPROVED', 'Approved by Staff'),
        ('REJECTED', 'Rejected by Staff'),
        ('EXECUTED_AUTONOMOUSLY', 'Executed Autonomously (Level 5)'),
        ('FAILED', 'Execution Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent = models.ForeignKey(AIAgent, on_delete=models.CASCADE, related_name='audit_logs')
    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='ai_audit_logs', null=True, blank=True)
    trigger_event = models.CharField(max_length=150)
    input_context = models.JSONField(default=dict)
    reasoning_summary = models.TextField()
    proposed_action_title = models.CharField(max_length=200, default='Operational Recommendation')
    proposed_payload = models.JSONField(default=dict)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='RECOMMENDED')
    autonomy_level_used = models.PositiveSmallIntegerField(default=3)
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_ai_actions')
    approval_notes = models.TextField(blank=True, default='')
    financial_impact_estimate = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    execution_result = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'AI Audit Log'
        verbose_name_plural = 'AI Audit Logs'

    def __str__(self):
        return f"[{self.created_at.strftime('%Y-%m-%d %H:%M')}] {self.agent.agent_type}: {self.proposed_action_title} ({self.status})"


class AIPolicyRule(models.Model):
    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='ai_policies', null=True, blank=True)
    agent_type = models.CharField(max_length=30, choices=AIAgent.AGENT_TYPE_CHOICES)
    rule_name = models.CharField(max_length=150)
    metric_name = models.CharField(max_length=50) # e.g. price_delta_percent, max_refund_amount
    min_threshold = models.FloatField(null=True, blank=True)
    max_threshold = models.FloatField(null=True, blank=True)
    require_human_approval = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['agent_type', 'rule_name']
        verbose_name = 'AI Policy Rule'
        verbose_name_plural = 'AI Policy Rules'

    def __str__(self):
        return f"{self.agent_type} Rule: {self.rule_name}"


class ConversationSession(models.Model):
    CHANNEL_CHOICES = [
        ('WEB_CHAT', 'Website Live Chat'),
        ('WHATSAPP', 'WhatsApp Concierge'),
        ('SMS', 'SMS Messaging'),
        ('VOICE', 'Telephone / Voice Assistant'),
        ('KIOSK', 'Lobby Self-Service Kiosk'),
        ('EMAIL', 'Email Concierge'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='guest_conversations', null=True, blank=True)
    guest = models.ForeignKey('guest.Guest', on_delete=models.SET_NULL, null=True, blank=True, related_name='ai_conversations')
    guest_identifier = models.CharField(max_length=100, blank=True, default='', help_text="Phone number, email, or session cookie")
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES, default='WEB_CHAT')
    language = models.CharField(max_length=10, default='en')
    is_active = models.BooleanField(default=True)
    sentiment_score = models.FloatField(default=0.8, help_text="Sentiment from -1.0 (Very Negative) to +1.0 (Very Positive)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        guest_name = self.guest.get_full_name() if self.guest else (self.guest_identifier or "Anonymous Guest")
        return f"Chat with {guest_name} via {self.get_channel_display()}"


class AgentMessage(models.Model):
    SENDER_CHOICES = [
        ('GUEST', 'Guest / Visitor'),
        ('AGENT', 'AI Receptionist Agent'),
        ('STAFF', 'Human Staff / Escaped Agent'),
        ('SYSTEM', 'System Notification'),
    ]

    session = models.ForeignKey(ConversationSession, on_delete=models.CASCADE, related_name='messages')
    sender_type = models.CharField(max_length=15, choices=SENDER_CHOICES, default='AGENT')
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.created_at.strftime('%H:%M:%S')}] {self.sender_type}: {self.content[:40]}"
