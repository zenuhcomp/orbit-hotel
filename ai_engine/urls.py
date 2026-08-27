from django.urls import path
from . import views

urlpatterns = [
    path('ai/command-center/', views.AICommandCenterView.as_view(), name='ai_command_center'),
    path('ai/action/<uuid:audit_id>/approve/', views.AIAgentActionApprovalView.as_view(), name='ai_action_approve'),
    path('ai/receptionist/', views.AIReceptionistChatView.as_view(), name='ai_receptionist'),
    path('ai/revenue/', views.AIRevenueWorkspaceView.as_view(), name='ai_revenue'),
    path('ai/knowledge-graph/', views.AIKnowledgeGraphView.as_view(), name='ai_knowledge_graph'),
    path('ai/conversational-bi/', views.AIConversationalBIView.as_view(), name='ai_conversational_bi'),
    path('ai/audit-trail/', views.AIAuditTrailListView.as_view(), name='ai_audit_trail'),
    path('ai/configurations/', views.AIConfigurationsView.as_view(), name='ai_configurations'),
    path('ai/configurations/<int:provider_id>/set-default/', views.AIProviderSetDefaultView.as_view(), name='ai_provider_set_default'),
    path('ai/configurations/<int:provider_id>/test/', views.AIProviderTestConnectionView.as_view(), name='ai_provider_test'),
    path('ai/configurations/agent/<int:agent_id>/assign/', views.AIAgentAssignProviderView.as_view(), name='ai_agent_assign_provider'),
    path('ai/agent/<str:agent_type>/dispatch/', views.AIAgentPlaybookDispatchView.as_view(), name='ai_agent_dispatch'),
]
