from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from core_enterprise.models import HotelGroup, Property, DynamicRatePlan
from room.models import Floor, Amenity, RoomType, Room
from guest.models import Guest
from main.models import Reservation, CheckIn, CheckOut
from operations.models import (
    StaffProfile, ServiceCategory, Service, ServiceOrder,
    Invoice, Payment, HousekeepingTask, MaintenanceTicket, ContactMessage,
    CentralTask, Supplier, InventoryItem, NightAuditLog
)
from ai_engine.models import AIAgent, AIAuditLog, ConversationSession, AgentMessage
from ai_engine.agent_runtime import AIAgentRuntime
from ai_engine.knowledge_graph import HospitalityKnowledgeGraph
from hospitality.models import (
    LoyaltyAccount, LoyaltyTransaction, RestaurantTable,
    MenuItem, DiningOrder, EventSpace, EventBooking
)
from iot_telemetry.models import SmartAsset, TelemetryEvent, EnergyConsumptionLog
from distribution.models import ChannelConnector, ChannelSyncLog, PromoCode


class HotelHubEnterpriseTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            username='admin',
            email='admin@hotelhub.com',
            password='password123'
        )
        self.phone_user = User.objects.create_superuser(
            username='+254700000000',
            email='admin@nitume.com',
            password='AdminPassword2026!'
        )
        self.client = Client()
        self.client.login(username='admin', password='password123')

        self.group = HotelGroup.objects.create(name="Aetheria Group", corporate_code="AETH")
        self.property = Property.objects.create(
            group=self.group,
            name="Grand Horizon Resort",
            code="GHLR",
            city="Miami Beach",
            country="USA"
        )

        self.floor = Floor.objects.create(floor_number=1, name="First Floor")
        self.room_type = RoomType.objects.create(
            name="Deluxe Suite",
            code="DLX",
            base_price=Decimal('150.00'),
            max_adults=2,
            max_children=1,
            bed_type="King Bed"
        )
        self.amenity = Amenity.objects.create(
            name="Ocean View",
            icon="water",
            price=Decimal('20.00')
        )

        self.room = Room.objects.create(
            room_number="101",
            floor=self.floor,
            room_type=self.room_type,
            price_per_night=Decimal('150.00'),
            capacity=3,
            status=Room.STATUS_AVAILABLE
        )
        self.room.amenities.add(self.amenity)

        self.guest = Guest.objects.create(
            title="Mr.",
            first_name="Alexander",
            last_name="Wright",
            email="alexander.wright@example.com",
            phone_number="+1 555-0199",
            government_id="PASSPORT-12345",
            vip_status=True
        )

        self.today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()

        self.reservation = Reservation.objects.create(
            room=self.room,
            guest=self.guest,
            check_in_date=self.today,
            check_out_date=self.today + timedelta(days=3),
            num_adults=2,
            created_by=self.user
        )

        self.invoice = Invoice.objects.create(
            reservation=self.reservation,
            guest=self.guest,
            due_date=self.reservation.check_out_date,
            tax_rate=Decimal('10.00')
        )
        self.invoice.recalculate_totals()
        self.invoice.save()

        self.staff_profile = StaffProfile.objects.create(
            user=self.user,
            staff_id="STAFF-001",
            role=StaffProfile.ROLE_MANAGER,
            department="Executive Management"
        )

        self.housekeeping_task = HousekeepingTask.objects.create(
            room=self.room,
            task_type=HousekeepingTask.TASK_DAILY,
            priority=HousekeepingTask.PRIORITY_MEDIUM,
            status=HousekeepingTask.STATUS_PENDING,
            assigned_staff=self.staff_profile
        )

        self.maintenance_ticket = MaintenanceTicket.objects.create(
            room=self.room,
            title="Sink tap dripping",
            category=MaintenanceTicket.CATEGORY_PLUMBING,
            priority='LOW',
            status=MaintenanceTicket.STATUS_REPORTED,
            reported_by=self.user
        )

        self.category = ServiceCategory.objects.create(name="Dining")
        self.service = Service.objects.create(
            category=self.category,
            name="Room Breakfast",
            price=Decimal('25.00')
        )

        self.contact_msg = ContactMessage.objects.create(
            name="John Smith",
            email="john@example.com",
            subject="Group Booking",
            message="Need 5 rooms"
        )

        # Loyalty
        self.loyalty = LoyaltyAccount.objects.create(
            guest=self.guest,
            membership_number="AETH-0001",
            tier='GOLD',
            points_balance=5000,
            lifetime_points=12000
        )

        # F&B
        self.table = RestaurantTable.objects.create(property=self.property, table_number="01", capacity=4)
        self.menu_item = MenuItem.objects.create(name="Grilled Salmon", price=Decimal('35.00'))

        # Event
        self.event_space = EventSpace.objects.create(property=self.property, name="Grand Ballroom", capacity_seated=200)
        self.event_booking = EventBooking.objects.create(
            property=self.property,
            event_space=self.event_space,
            organizer=self.guest,
            event_name="Annual Tech Gala",
            start_time=timezone.now() + timedelta(days=5),
            end_time=timezone.now() + timedelta(days=6),
            attendees_count=100,
            total_quote=Decimal('5000.00'),
            is_confirmed=True
        )

        # IoT Asset
        self.asset = SmartAsset.objects.create(
            property=self.property,
            room=self.room,
            asset_name="AC-101",
            asset_type="HVAC",
            device_uid="DEV-101-AC",
            current_health_score=95.0
        )

        # Channel
        self.channel = ChannelConnector.objects.create(
            property=self.property,
            channel_type="BOOKING_COM",
            channel_name="Booking.com"
        )

        # Central Task & Inventory
        self.central_task = CentralTask.objects.create(
            title="VIP Champagne Setup",
            department="FRONT_DESK",
            priority="HIGH",
            status="PENDING"
        )
        self.supplier = Supplier.objects.create(name="Linens Co.")
        self.inventory_item = InventoryItem.objects.create(
            name="Bath Towels",
            sku="TOWEL-01",
            current_stock=50,
            minimum_par_level=20,
            supplier=self.supplier
        )

    def test_room_effective_rate_with_amenities(self):
        self.assertEqual(self.room.get_effective_nightly_rate(), Decimal('170.00'))

    def test_reservation_creation_and_estimated_cost(self):
        self.assertEqual(self.reservation.get_nights(), 3)
        self.assertEqual(self.reservation.estimated_total, Decimal('510.00'))

    def test_guest_total_bookings_count(self):
        self.assertEqual(self.guest.get_total_bookings_count(), 1)

    def test_date_conflict_overlap_prevention(self):
        check_in = self.today + timedelta(days=10)
        check_out = self.today + timedelta(days=15)

        Reservation.objects.create(
            room=self.room,
            guest=self.guest,
            check_in_date=check_in,
            check_out_date=check_out,
            status=Reservation.STATUS_CONFIRMED
        )

        self.assertFalse(self.room.is_available_for_dates(check_in + timedelta(days=1), check_out - timedelta(days=1)))
        self.assertFalse(self.room.is_available_for_dates(check_in - timedelta(days=2), check_in + timedelta(days=2)))
        self.assertTrue(self.room.is_available_for_dates(check_out, check_out + timedelta(days=3)))

    def test_check_in_workflow(self):
        check_in = CheckIn.objects.create(
            reservation=self.reservation,
            keycard_number="CARD-101",
            initial_deposit=Decimal('100.00'),
            receptionist=self.user
        )
        self.reservation.refresh_from_db()
        self.room.refresh_from_db()
        self.assertEqual(self.reservation.status, Reservation.STATUS_CHECKED_IN)
        self.assertEqual(self.room.status, Room.STATUS_OCCUPIED)

    def test_check_out_workflow_triggers_housekeeping(self):
        check_in = CheckIn.objects.create(
            reservation=self.reservation,
            keycard_number="CARD-101",
            receptionist=self.user
        )
        check_out = CheckOut.objects.create(
            check_in=check_in,
            actual_stay_days=3,
            receptionist=self.user
        )
        self.reservation.refresh_from_db()
        self.room.refresh_from_db()
        self.assertEqual(self.reservation.status, Reservation.STATUS_CHECKED_OUT)
        self.assertEqual(self.room.status, Room.STATUS_CLEANING)

        hk = HousekeepingTask.objects.filter(room=self.room, task_type=HousekeepingTask.TASK_CHECKOUT).first()
        self.assertIsNotNone(hk)

    def test_services_and_invoice_recalculation_and_payments(self):
        ServiceOrder.objects.create(
            reservation=self.reservation,
            service=self.service,
            quantity=2,
            unit_price=self.service.price,
            status=ServiceOrder.STATUS_DELIVERED
        )
        self.invoice.recalculate_totals()
        self.invoice.save()

        # 3 nights: Room = 450, Amenities = 60, Services = 50 => Subtotal 560
        # Tax 10% = 56.00 => Total = 616.00
        self.assertEqual(self.invoice.room_charges, Decimal('450.00'))
        self.assertEqual(self.invoice.amenities_charges, Decimal('60.00'))
        self.assertEqual(self.invoice.service_charges, Decimal('50.00'))
        self.assertEqual(self.invoice.total_amount, Decimal('616.00'))

        Payment.objects.create(
            invoice=self.invoice,
            amount=Decimal('616.00'),
            payment_method=Payment.METHOD_CREDIT_CARD,
            processed_by=self.user
        )
        self.invoice.refresh_from_db()
        self.assertEqual(self.invoice.status, Invoice.STATUS_PAID)
        self.assertEqual(self.invoice.balance_due, Decimal('0.00'))

    # =========================================================================
    def test_custom_credentials_login(self):
        # 1. Test login with phone number as username
        login_success = self.client.login(username='+254700000000', password='AdminPassword2026!')
        self.assertTrue(login_success)

        # 2. Test login with email as username
        self.client.logout()
        login_email_success = self.client.login(username='admin@nitume.com', password='AdminPassword2026!')
        self.assertTrue(login_email_success)

    def test_ai_all_10_domain_agents_playbooks(self):
        # 1. AI Reception Agent
        rec_res = AIAgentRuntime.run_reception_agent("Do you have available rooms?", guest=self.guest)
        self.assertIn("available", rec_res['reply'].lower())

        # 2. AI Revenue Agent
        rev_res = AIAgentRuntime.run_revenue_agent(property_obj=self.property, mode='ADVISORY', auto_apply=False)
        self.assertGreater(len(rev_res['recommendations']), 0)

        # 3. AI Housekeeping Agent
        hk_res = AIAgentRuntime.run_housekeeping_optimizer(property_obj=self.property)
        self.assertTrue('assignments' in hk_res)

        # 4. AI Maintenance Agent
        mnt_res = AIAgentRuntime.run_predictive_maintenance_scan(property_obj=self.property)
        self.assertGreater(len(mnt_res['alerts']), 0)

        # 5. AI Operations Manager
        ops_res = AIAgentRuntime.generate_operations_briefing(property_obj=self.property)
        self.assertIn("Executive Team", ops_res['briefing_text'])

        # 6. AI Finance Agent
        fin_res = AIAgentRuntime.run_finance_agent(property_obj=self.property)
        self.assertTrue('flagged_folios' in fin_res)

        # 7. AI Marketing Agent
        mkt_res = AIAgentRuntime.run_marketing_agent(property_obj=self.property)
        self.assertGreater(len(mkt_res['campaigns']), 0)

        # 8. AI Procurement Agent
        proc_res = AIAgentRuntime.run_procurement_agent(property_obj=self.property)
        self.assertTrue('reorders' in proc_res)

        # 9. AI Reputation Agent
        rep_res = AIAgentRuntime.run_reputation_agent(property_obj=self.property)
        self.assertGreater(len(rep_res['reviews']), 0)

        # 10. AI Sales & Events Agent
        sales_res = AIAgentRuntime.run_sales_events_agent(property_obj=self.property)
        self.assertTrue('proposals' in sales_res)

        # Verify all 10 domain agents have recorded audit logs
        total_logs = AIAuditLog.objects.count()
        self.assertGreaterEqual(total_logs, 10)

    def test_ai_agent_dispatch_view(self):
        for atype in ['FINANCE', 'MARKETING', 'PROCUREMENT', 'REPUTATION', 'SALES', 'HOUSEKEEPING', 'MAINTENANCE', 'REVENUE', 'RECEPTION', 'OPS_MANAGER']:
            response = self.client.post(f'/ai/agent/{atype}/dispatch/')
            self.assertEqual(response.status_code, 302)

    def test_ai_reception_agent_response(self):
        result = AIAgentRuntime.run_reception_agent("Do you have any available rooms tonight?", guest=self.guest)
        self.assertIn("available", result['reply'].lower())
        self.assertTrue(AIAuditLog.objects.filter(id=result['audit_id']).exists())

    def test_ai_revenue_dynamic_pricing(self):
        result = AIAgentRuntime.run_revenue_agent(property_obj=self.property, mode='ADVISORY', auto_apply=False)
        self.assertGreater(len(result['recommendations']), 0)
        self.assertIn('recommended_price', result['recommendations'][0])

    def test_knowledge_graph_traversal(self):
        graph = HospitalityKnowledgeGraph.get_global_graph_data()
        self.assertGreater(len(graph['nodes']), 0)
        self.assertGreater(len(graph['links']), 0)

        g360 = HospitalityKnowledgeGraph.get_guest_360_graph(self.guest.id)
        self.assertIsNotNone(g360)
        self.assertEqual(g360['full_name'], self.guest.get_full_name())

    def test_loyalty_transactions_and_tier_recalculation(self):
        LoyaltyTransaction.objects.create(
            account=self.loyalty,
            points=15000,
            transaction_type='EARNED'
        )
        self.loyalty.refresh_from_db()
        self.assertEqual(self.loyalty.points_balance, 20000)
        self.assertEqual(self.loyalty.tier, 'PLATINUM')

    def test_fnb_room_billing(self):
        response = self.client.post('/dining/', {
            'reservation_id': self.reservation.id,
            'items': [self.menu_item.id],
            'notes': 'Room delivery'
        })
        self.assertEqual(response.status_code, 302)
        order = DiningOrder.objects.filter(reservation=self.reservation).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.status, 'BILLED')

    def test_night_audit_execution(self):
        response = self.client.post('/night-audit/')
        self.assertEqual(response.status_code, 302)
        audit = NightAuditLog.objects.filter(audit_date=self.today).first()
        self.assertIsNotNone(audit)

    def test_interchangeable_ai_providers_registry(self):
        from ai_engine.providers.registry import LLMProviderRegistry
        from ai_engine.providers.base import BaseLLMProvider, LLMResponse

        # 1. Verify default providers are supported
        supported = LLMProviderRegistry.list_supported_providers()
        self.assertIn('GEMINI', supported)
        self.assertIn('ANTHROPIC', supported)
        self.assertIn('OPENAI', supported)
        self.assertIn('OPENCODE', supported)
        self.assertIn('OLLAMA', supported)

        # 2. Test instantiation and connection test for each provider
        for ptype in ['GEMINI', 'ANTHROPIC', 'OPENAI', 'OPENCODE', 'OLLAMA']:
            prov_cls = LLMProviderRegistry.get_provider_class(ptype)
            prov = prov_cls(model_name=f"test-{ptype.lower()}")
            success, msg = prov.test_connection()
            self.assertTrue(success)

        # 3. Test dynamic provider registration for future extensions
        class CustomMistralProvider(BaseLLMProvider):
            def get_provider_type(self): return "MISTRAL"
            def generate_chat(self, messages, **kwargs): return LLMResponse(content="Mistral Output", model="mistral-large", provider="Mistral AI")
            def test_connection(self): return True, "Mistral Connected"

        LLMProviderRegistry.register_provider("MISTRAL", CustomMistralProvider)
        mistral_inst = LLMProviderRegistry.get_provider_class("MISTRAL")(model_name="mistral-large")
        self.assertEqual(mistral_inst.get_provider_type(), "MISTRAL")
        res = mistral_inst.generate_chat([{"role": "user", "content": "Hello"}])
        self.assertEqual(res.content, "Mistral Output")

    def test_ai_provider_switching_preserves_agent_process_flow(self):
        from ai_engine.models import AIProviderConfig
        
        # Create configs for all 5 providers
        gemini_cfg = AIProviderConfig.objects.create(name="Gemini Flash", provider_type="GEMINI", model_name="gemini-1.5-flash", is_active_default=True)
        claude_cfg = AIProviderConfig.objects.create(name="Claude 3.5", provider_type="ANTHROPIC", model_name="claude-3-5-sonnet-20241022", is_active_default=False)
        openai_cfg = AIProviderConfig.objects.create(name="GPT-4o", provider_type="OPENAI", model_name="gpt-4o", is_active_default=False)
        opencode_cfg = AIProviderConfig.objects.create(name="DeepSeek V3", provider_type="OPENCODE", model_name="deepseek-chat", is_active_default=False)
        ollama_cfg = AIProviderConfig.objects.create(name="Local Ollama", provider_type="OLLAMA", model_name="llama3.1:8b", is_active_default=False)

        # Process flow execution under Gemini
        res1 = AIAgentRuntime.run_reception_agent("Do you have available rooms?", guest=self.guest)
        self.assertIn("available", res1['reply'].lower())

        # Switch to Anthropic Claude -> Process flow remains identical
        claude_cfg.is_active_default = True
        claude_cfg.save()
        res2 = AIAgentRuntime.run_reception_agent("What is check-in time?", guest=self.guest)
        self.assertIn("check-in", res2['reply'].lower())

        # Switch to OpenAI -> Process flow remains identical
        openai_cfg.is_active_default = True
        openai_cfg.save()
        res3 = AIAgentRuntime.run_reception_agent("Do you offer breakfast?", guest=self.guest)
        self.assertIn("dining", res3['reply'].lower())

        # Switch to OpenCode / DeepSeek
        opencode_cfg.is_active_default = True
        opencode_cfg.save()
        res4 = AIAgentRuntime.run_reception_agent("What is the wifi password?", guest=self.guest)
        self.assertIn("wi-fi", res4['reply'].lower())

        # Switch to Local Ollama
        ollama_cfg.is_active_default = True
        ollama_cfg.save()
        res5 = AIAgentRuntime.run_reception_agent("Is parking available?", guest=self.guest)
        self.assertIsNotNone(res5['reply'])

        # Specific Agent Override
        revenue_agent = AIAgentRuntime.get_or_create_agent('REVENUE')
        revenue_agent.provider = claude_cfg
        revenue_agent.save()
        rev_provider = AIAgentRuntime.get_provider_for_agent(revenue_agent)
        self.assertEqual(rev_provider.get_provider_type(), "ANTHROPIC")

    def test_ai_configurations_views(self):
        # 1. GET AI Configurations View
        response = self.client.get('/ai/configurations/')
        self.assertEqual(response.status_code, 200)

        # 2. POST create custom provider
        response = self.client.post('/ai/configurations/', {
            'name': 'Custom Groq Gateway',
            'provider_type': 'CUSTOM',
            'model_name': 'llama-3.3-70b-versatile',
            'api_endpoint': 'https://api.groq.com/openai/v1',
            'api_key': 'gsk-test',
        })
        self.assertEqual(response.status_code, 302)

        # 3. POST set default
        from ai_engine.models import AIProviderConfig
        prov = AIProviderConfig.objects.first()
        response = self.client.post(f'/ai/configurations/{prov.id}/set-default/')
        self.assertEqual(response.status_code, 302)

        # 4. POST test connection
        response = self.client.post(f'/ai/configurations/{prov.id}/test/')
        self.assertEqual(response.status_code, 302)

    def test_all_endpoints_http_200(self):
        urls = [
            '/',
            '/ai/command-center/',
            '/ai/receptionist/',
            '/ai/revenue/',
            '/ai/knowledge-graph/',
            '/ai/conversational-bi/',
            '/ai/audit-trail/',
            '/ai/configurations/',
            '/dining/',
            '/events/',
            '/loyalty/',
            f'/guests/{self.guest.id}/360/',
            '/iot/',
            '/distribution/channels/',
            '/book/',
            '/tasks/',
            '/inventory/',
            '/night-audit/',
            '/mobile/staff/',
            '/mobile/manager/',
            '/guests/',
            f'/guests/{self.guest.id}/',
            '/guests/create/',
            f'/guests/{self.guest.id}/edit/',
            '/rooms/',
            f'/rooms/{self.room.id}/',
            '/rooms/create/',
            f'/rooms/{self.room.id}/edit/',
            '/room-types/',
            '/room-types/create/',
            '/amenities/',
            '/amenities/create/',
            '/floors/',
            '/floors/create/',
            '/reservations/',
            f'/reservations/{self.reservation.id}/',
            '/reservations/create/',
            f'/reservations/{self.reservation.id}/edit/',
            '/housekeeping/',
            '/housekeeping/create/',
            f'/housekeeping/{self.housekeeping_task.id}/edit/',
            '/maintenance/',
            '/maintenance/create/',
            f'/maintenance/{self.maintenance_ticket.id}/edit/',
            '/services/',
            '/services/create/',
            '/invoices/',
            f'/invoices/{self.invoice.id}/',
            f'/invoices/{self.invoice.id}/print/',
            '/staff/',
            '/staff/create/',
            '/contact/',
            '/contact/success/',
            '/inquiries/',
            f'/inquiries/{self.contact_msg.id}/',
            '/about/',
            '/accounts/profile/',
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(
                    response.status_code, 200,
                    f"URL {url} failed with status {response.status_code}"
                )

