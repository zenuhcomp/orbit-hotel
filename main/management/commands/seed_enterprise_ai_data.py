from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta, time, date
from decimal import Decimal

from core_enterprise.models import HotelGroup, Property, ClusterOrWing, DynamicRatePlan, PropertyFacility
from room.models import Floor, Amenity, RoomType, Room
from guest.models import Guest
from main.models import Reservation, CheckIn, CheckOut
from operations.models import (
    StaffProfile, ServiceCategory, Service, ServiceOrder,
    Invoice, Payment, HousekeepingTask, MaintenanceTicket, ContactMessage,
    CentralTask, Supplier, InventoryItem, PurchaseOrder, NightAuditLog
)
from ai_engine.models import AIAgent, AIAuditLog, AIPolicyRule, AIProviderConfig
from hospitality.models import (
    LoyaltyAccount, LoyaltyTransaction, RestaurantTable,
    MenuItem, DiningOrder, EventSpace, EventBooking, GuestPreference
)
from iot_telemetry.models import SmartAsset, TelemetryEvent, EnergyConsumptionLog
from distribution.models import ChannelConnector, ChannelSyncLog, PromoCode


class Command(BaseCommand):
    help = 'Seeds the full enterprise AI-native hotel management ecosystem with realistic data'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("🌟 Seeding Futuristic AI-Native HotelHub Ecosystem..."))

        # 1. Superuser & Staff
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@hotelhub.com', 'is_staff': True, 'is_superuser': True}
        )
        admin_user.set_password('admin123')
        admin_user.save()

        manager_user, _ = User.objects.get_or_create(
            username='manager',
            defaults={'first_name': 'Sarah', 'last_name': 'Jenkins', 'email': 'sarah@hotelhub.com', 'is_staff': True}
        )
        manager_user.set_password('password123')
        manager_user.save()

        StaffProfile.objects.get_or_create(
            user=manager_user,
            defaults={'staff_id': 'STAFF-MGR', 'role': StaffProfile.ROLE_MANAGER, 'department': 'Executive Management'}
        )

        reception_user, _ = User.objects.get_or_create(
            username='reception1',
            defaults={'first_name': 'David', 'last_name': 'Miller', 'email': 'david@hotelhub.com', 'is_staff': True}
        )
        reception_user.set_password('password123')
        reception_user.save()

        StaffProfile.objects.get_or_create(
            user=reception_user,
            defaults={'staff_id': 'STAFF-REC-1', 'role': StaffProfile.ROLE_RECEPTIONIST, 'department': 'Front Desk'}
        )

        maid_user, _ = User.objects.get_or_create(
            username='cleaner1',
            defaults={'first_name': 'Maria', 'last_name': 'Garcia', 'email': 'maria@hotelhub.com', 'is_staff': True}
        )
        maid_user.set_password('password123')
        maid_user.save()

        StaffProfile.objects.get_or_create(
            user=maid_user,
            defaults={'staff_id': 'STAFF-HK-1', 'role': StaffProfile.ROLE_HOUSEKEEPING, 'department': 'Housekeeping'}
        )

        tech_user, _ = User.objects.get_or_create(
            username='tech1',
            defaults={'first_name': 'James', 'last_name': 'Wilson', 'email': 'james@hotelhub.com', 'is_staff': True}
        )
        tech_user.set_password('password123')
        tech_user.save()

        StaffProfile.objects.get_or_create(
            user=tech_user,
            defaults={'staff_id': 'STAFF-TECH-1', 'role': StaffProfile.ROLE_MAINTENANCE, 'department': 'Engineering'}
        )

        # 2. Hotel Group & Property
        group, _ = HotelGroup.objects.get_or_create(
            corporate_code='AETHERIA',
            defaults={
                'name': 'Aetheria Hospitality & Resorts Group',
                'hq_country': 'United States',
                'base_currency': 'USD',
                'description': 'Global portfolio of luxury AI-native hotels and eco-resorts.'
            }
        )

        prop, _ = Property.objects.get_or_create(
            code='GHLR',
            defaults={
                'group': group,
                'name': 'Grand Horizon Luxury Resort & Spa',
                'property_type': 'RESORT',
                'city': 'Miami Beach',
                'country': 'United States',
                'currency': 'USD',
                'address': '4400 Ocean Drive, Miami Beach, FL 33140',
                'email': 'concierge@grandhorizon.com',
                'phone': '+1 (305) 555-0188'
            }
        )

        # Facilities
        PropertyFacility.objects.get_or_create(property=prop, name='Aura Wellness Spa & Hydrotherapy', defaults={'facility_type': 'Spa'})
        PropertyFacility.objects.get_or_create(property=prop, name='Azure Infinity Pool & Cabanas', defaults={'facility_type': 'Pool'})
        PropertyFacility.objects.get_or_create(property=prop, name='Horizon Grand Ballroom', defaults={'facility_type': 'Conference'})

        # 3. Floors & Room Types
        floors = []
        for fn, name in [(1, 'Ground Floor - Garden Wing'), (2, 'Second Floor - Ocean Wing'), (3, 'Third Floor - Executive Wing'), (4, 'Fourth Floor - Penthouse Suite Level')]:
            fl, _ = Floor.objects.get_or_create(floor_number=fn, defaults={'name': name})
            floors.append(fl)

        # Amenities
        amenities = []
        for aname, icon, price in [
            ('Ocean View Balcony', 'fa-water', Decimal('25.00')),
            ('Private Whirlpool Jacuzzi', 'fa-hot-tub-person', Decimal('45.00')),
            ('Artisanal Espresso Bar', 'fa-mug-hot', Decimal('15.00')),
            ('Gourmet Buffet Breakfast', 'fa-utensils', Decimal('30.00')),
            ('Dedicated Butler Service', 'fa-user-tie', Decimal('80.00')),
        ]:
            am, _ = Amenity.objects.get_or_create(name=aname, defaults={'icon': icon, 'price': price})
            amenities.append(am)

        # Room Types
        room_types = {}
        for rt_data in [
            ('Deluxe King Suite', 'DLX', Decimal('180.00'), 2, 1, 'King Bed'),
            ('Executive Ocean Villa', 'VIL', Decimal('320.00'), 3, 2, 'King Bed + Daybed'),
            ('Presidential Penthouse', 'PNT', Decimal('650.00'), 4, 2, '2x King Beds'),
            ('Standard Garden Queen', 'STD', Decimal('120.00'), 2, 0, 'Queen Bed'),
        ]:
            rt = RoomType.objects.filter(code=rt_data[1]).first() or RoomType.objects.filter(name=rt_data[0]).first()
            if not rt:
                rt = RoomType.objects.create(
                    name=rt_data[0],
                    code=rt_data[1],
                    base_price=rt_data[2],
                    max_adults=rt_data[3],
                    max_children=rt_data[4],
                    bed_type=rt_data[5]
                )
            else:
                rt.name = rt_data[0]
                rt.code = rt_data[1]
                rt.base_price = rt_data[2]
                rt.max_adults = rt_data[3]
                rt.max_children = rt_data[4]
                rt.bed_type = rt_data[5]
                rt.save()
            room_types[rt_data[1]] = rt

        # 4. Rooms Fleet
        rooms_config = [
            ('101', floors[0], room_types['STD'], Decimal('120.00'), Room.STATUS_AVAILABLE),
            ('102', floors[0], room_types['STD'], Decimal('120.00'), Room.STATUS_AVAILABLE),
            ('201', floors[1], room_types['DLX'], Decimal('180.00'), Room.STATUS_OCCUPIED),
            ('202', floors[1], room_types['DLX'], Decimal('180.00'), Room.STATUS_AVAILABLE),
            ('203', floors[1], room_types['DLX'], Decimal('180.00'), Room.STATUS_CLEANING),
            ('301', floors[2], room_types['VIL'], Decimal('320.00'), Room.STATUS_OCCUPIED),
            ('302', floors[2], room_types['VIL'], Decimal('320.00'), Room.STATUS_AVAILABLE),
            ('304', floors[2], room_types['VIL'], Decimal('320.00'), Room.STATUS_MAINTENANCE),
            ('401', floors[3], room_types['PNT'], Decimal('650.00'), Room.STATUS_OCCUPIED),
            ('402', floors[3], room_types['PNT'], Decimal('650.00'), Room.STATUS_AVAILABLE),
        ]

        created_rooms = {}
        for rnum, fl, rtype, price, status in rooms_config:
            r, _ = Room.objects.get_or_create(
                room_number=rnum,
                defaults={
                    'floor': fl,
                    'room_type': rtype,
                    'price_per_night': price,
                    'capacity': rtype.max_adults,
                    'status': status
                }
            )
            r.amenities.add(amenities[0])
            created_rooms[rnum] = r

        # 5. Guests & Stays
        guests_data = [
            ('Mr.', 'Elena', 'Rostova', 'elena.rostova@techcorp.io', '+1 (415) 555-0199', 'PASSPORT-RU-9921', True, 'Monaco'),
            ('Dr.', 'Marcus', 'Vance', 'm.vance@stanford.edu', '+1 (650) 555-0144', 'NATIONAL_ID-US-4819', True, 'United States'),
            ('Ms.', 'Sophia', 'Al-Mansoor', 'sophia@mansoor-holdings.ae', '+971 50 555 1290', 'PASSPORT-UAE-5819', True, 'United Arab Emirates'),
            ('Prof.', 'Liam', 'O’Connor', 'liam@oxford.ac.uk', '+44 20 7946 0912', 'PASSPORT-UK-1092', False, 'United Kingdom'),
        ]

        created_guests = []
        for title, fn, ln, email, phone, doc, vip, nat in guests_data:
            g, _ = Guest.objects.get_or_create(
                email=email,
                defaults={
                    'title': title,
                    'first_name': fn,
                    'last_name': ln,
                    'phone_number': phone,
                    'government_id': doc,
                    'vip_status': vip,
                    'nationality': nat,
                    'notes': 'Prefers high floor, evening turndown, and sparkling water.'
                }
            )
            created_guests.append(g)

            # Loyalty Account
            LoyaltyAccount.objects.get_or_create(
                guest=g,
                defaults={
                    'membership_number': f"AETH-{g.id:04d}",
                    'tier': 'PLATINUM' if vip else 'GOLD',
                    'points_balance': 18500 if vip else 6200,
                    'lifetime_points': 34000 if vip else 8500,
                    'total_spend_usd': Decimal('6450.00') if vip else Decimal('1820.00'),
                    'churn_risk_score': 0.08
                }
            )

        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()

        # Reservations
        res1, _ = Reservation.objects.get_or_create(
            room=created_rooms['201'],
            guest=created_guests[0],
            check_in_date=today,
            check_out_date=today + timedelta(days=4),
            defaults={'status': Reservation.STATUS_CHECKED_IN, 'num_adults': 2, 'created_by': admin_user}
        )
        inv1, _ = Invoice.objects.get_or_create(reservation=res1, guest=created_guests[0], due_date=res1.check_out_date)
        inv1.recalculate_totals()
        inv1.save()

        res2, _ = Reservation.objects.get_or_create(
            room=created_rooms['301'],
            guest=created_guests[1],
            check_in_date=today - timedelta(days=1),
            check_out_date=today + timedelta(days=3),
            defaults={'status': Reservation.STATUS_CHECKED_IN, 'num_adults': 2, 'created_by': admin_user}
        )
        inv2, _ = Invoice.objects.get_or_create(reservation=res2, guest=created_guests[1], due_date=res2.check_out_date)
        inv2.recalculate_totals()
        inv2.save()

        # 6. AI Model Providers & 10 AI Agents
        providers_data = [
            ('Google Gemini (Flash/Pro)', 'GEMINI', 'gemini-1.5-flash', True, ''),
            ('Anthropic Claude 3.5 Sonnet', 'ANTHROPIC', 'claude-3-5-sonnet-20241022', False, ''),
            ('OpenAI GPT-4o', 'OPENAI', 'gpt-4o', False, ''),
            ('OpenCode / DeepSeek V3', 'OPENCODE', 'deepseek-chat', False, 'https://api.deepseek.com/v1'),
            ('Local Ollama (Llama 3.1)', 'OLLAMA', 'llama3.1:8b', False, 'http://localhost:11434'),
        ]

        created_providers = {}
        for pname, ptype, model, is_def, endpoint in providers_data:
            prov, _ = AIProviderConfig.objects.get_or_create(
                provider_type=ptype,
                defaults={
                    'name': pname,
                    'model_name': model,
                    'is_active_default': is_def,
                    'api_endpoint': endpoint
                }
            )
            created_providers[ptype] = prov

        for code, name in AIAgent.AGENT_TYPE_CHOICES:
            agent, _ = AIAgent.objects.get_or_create(
                agent_type=code,
                property=prop,
                defaults={
                    'display_name': name,
                    'autonomy_level': 4 if code in ['REVENUE', 'FINANCE'] else 5,
                    'total_actions_count': 142 if code == 'RECEPTION' else 86,
                    'success_rate_percent': 99.4
                }
            )

        # 7. IoT Telemetry
        hvac_asset, _ = SmartAsset.objects.get_or_create(
            device_uid='DEV-HVAC-304',
            defaults={
                'property': prop,
                'room': created_rooms['304'],
                'asset_name': 'Carrier VRF Climate Unit #AC-304',
                'asset_type': 'HVAC',
                'current_health_score': 74.5,
                'is_online': True
            }
        )
        TelemetryEvent.objects.get_or_create(
            asset=hvac_asset,
            metric_name='temperature_c',
            defaults={'metric_value': 28.4, 'is_anomaly': True}
        )

        lock_asset, _ = SmartAsset.objects.get_or_create(
            device_uid='DEV-LOCK-201',
            defaults={
                'property': prop,
                'room': created_rooms['201'],
                'asset_name': 'Assa Abloy VingCard RFID #LCK-201',
                'asset_type': 'LOCK',
                'current_health_score': 99.0,
                'is_online': True
            }
        )

        # Energy log
        EnergyConsumptionLog.objects.get_or_create(
            property=prop,
            date=today,
            defaults={
                'total_kwh': Decimal('482.40'),
                'total_water_gallons': Decimal('1920.00'),
                'carbon_footprint_kg': Decimal('174.50'),
                'ai_saved_kwh': Decimal('52.00')
            }
        )

        # 8. F&B POS & Dining
        for tnum, cap, loc in [('01', 2, 'Ocean Terrace'), ('02', 4, 'Main Dining Room'), ('03', 6, 'Executive Lounge'), ('04', 4, 'Poolside')]:
            RestaurantTable.objects.get_or_create(property=prop, table_number=tnum, defaults={'capacity': cap, 'location_area': loc})

        for cat, mname, mprice in [
            ('MAIN', 'Pan-Seared Chilean Sea Bass', Decimal('42.00')),
            ('MAIN', 'Wagyu Beef Tenderloin', Decimal('58.00')),
            ('APPETIZER', 'Truffle Burrata & Heirloom Tomatoes', Decimal('22.00')),
            ('BEVERAGE', 'Horizon Smoked Old Fashioned', Decimal('18.00')),
            ('BREAKFAST', 'Eggs Benedict Royale with Smoked Salmon', Decimal('26.00')),
        ]:
            MenuItem.objects.get_or_create(name=mname, defaults={'category': cat, 'price': mprice, 'cost_of_goods': mprice * Decimal('0.28')})

        # 9. Event Spaces
        space1, _ = EventSpace.objects.get_or_create(
            property=prop,
            name='Horizon Grand Ballroom',
            defaults={'capacity_seated': 250, 'capacity_cocktail': 400, 'day_rate': Decimal('2800.00')}
        )

        EventBooking.objects.get_or_create(
            property=prop,
            event_space=space1,
            organizer=created_guests[0],
            event_name='Global AI Hospitality Leaders Summit',
            defaults={
                'event_type': 'CONFERENCE',
                'start_time': timezone.now() + timedelta(days=12),
                'end_time': timezone.now() + timedelta(days=13),
                'attendees_count': 180,
                'total_quote': Decimal('12500.00'),
                'is_confirmed': True,
                'beo_notes': 'Keynote AV setup, live simultaneous translation, buffet luncheon.'
            }
        )

        # 10. Channel Connectors
        for ctype, cname, markup in [
            ('BOOKING_COM', 'Booking.com (OTA Direct Sync)', Decimal('15.00')),
            ('EXPEDIA', 'Expedia Group Partner Central', Decimal('15.00')),
            ('AIRBNB', 'Airbnb Luxury Collection iCal', Decimal('12.00')),
            ('GDS_SABRE', 'Sabre / Amadeus Global GDS Network', Decimal('10.00')),
            ('DIRECT_WEB', 'HotelHub Direct Web Engine (0% Comm)', Decimal('0.00')),
        ]:
            ChannelConnector.objects.get_or_create(
                channel_type=ctype,
                property=prop,
                defaults={'channel_name': cname, 'rate_markup_percent': markup, 'sync_status': 'HEALTHY'}
            )

        # Promo Code
        PromoCode.objects.get_or_create(
            code='SUMMER2026',
            property=prop,
            defaults={'discount_percent': Decimal('15.00'), 'max_uses': 500, 'times_used': 42}
        )

        # 11. Central Tasks, Inventory & Night Audit
        CentralTask.objects.get_or_create(
            title='VIP Pre-Arrival Ocean Suite Welcome Amenities',
            defaults={
                'department': 'FRONT_DESK',
                'priority': 'HIGH',
                'status': 'IN_PROGRESS',
                'description': 'Deliver chilled vintage champagne and artisanal macaron box to Room 201 for Elena Rostova.',
                'ai_generated': True
            }
        )

        supp, _ = Supplier.objects.get_or_create(
            name='Luxury Linens & Hospitality Supplies Co.',
            defaults={'category': 'Linens & Bedding', 'rating': 4.9, 'email': 'orders@luxurylinens.com'}
        )

        InventoryItem.objects.get_or_create(
            sku='SKU-EGY-TOWEL-01',
            defaults={'name': 'Egyptian Cotton Bath Towel 800 GSM', 'category': 'Linens', 'current_stock': 120, 'minimum_par_level': 40, 'unit_cost': Decimal('14.50'), 'supplier': supp}
        )

        # 12. Dynamic Rate Plan
        DynamicRatePlan.objects.get_or_create(
            property=prop,
            room_type=room_types['DLX'],
            start_date=today,
            end_date=today + timedelta(days=7),
            defaults={
                'name': 'AI Peak Surge Yield (Deluxe Suite)',
                'multiplier': Decimal('1.20'),
                'override_price': Decimal('216.00'),
                'ai_generated': True,
                'reason': 'Occupancy pacing at 80% with high international flight search velocity.'
            }
        )

        self.stdout.write(self.style.SUCCESS("✅ Futuristic AI-Native HotelHub Ecosystem successfully seeded!"))
