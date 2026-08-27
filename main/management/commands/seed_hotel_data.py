from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from room.models import Floor, Amenity, RoomType, Room
from guest.models import Guest
from main.models import Reservation, CheckIn
from operations.models import (
    StaffProfile, ServiceCategory, Service, ServiceOrder,
    Invoice, Payment, HousekeepingTask, MaintenanceTicket, ContactMessage
)


class Command(BaseCommand):
    help = 'Seeds production sample data for HotelHub system'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS("--- Seeding HotelHub Database ---"))

        # 1. Superuser / Admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@hotelhub.com',
                'first_name': 'Hotel',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Created admin user (username: admin, password: admin123)"))

        # 2. Staff Profiles
        staff_roles = [
            ('manager', 'Sarah', 'Jenkins', 'STAFF-001', StaffProfile.ROLE_MANAGER, 'Management', '+1 555-0101'),
            ('reception1', 'David', 'Miller', 'STAFF-002', StaffProfile.ROLE_RECEPTIONIST, 'Front Desk', '+1 555-0102'),
            ('cleaner1', 'Maria', 'Garcia', 'STAFF-003', StaffProfile.ROLE_HOUSEKEEPING, 'Housekeeping', '+1 555-0103'),
            ('tech1', 'James', 'Wilson', 'STAFF-004', StaffProfile.ROLE_MAINTENANCE, 'Engineering', '+1 555-0104'),
            ('cashier1', 'Emma', 'Brown', 'STAFF-005', StaffProfile.ROLE_CASHIER, 'Finance', '+1 555-0105'),
        ]
        staff_map = {}
        for username, fname, lname, staff_id, role, dept, phone in staff_roles:
            u, _ = User.objects.get_or_create(
                username=username,
                defaults={'first_name': fname, 'last_name': lname, 'email': f"{username}@hotelhub.com"}
            )
            u.set_password('password123')
            u.save()
            sp, _ = StaffProfile.objects.get_or_create(
                user=u,
                defaults={
                    'staff_id': staff_id,
                    'role': role,
                    'department': dept,
                    'phone_number': phone,
                }
            )
            staff_map[role] = sp

        # 3. Floors
        floors_data = [
            (0, "Ground Floor", "Lobby, Lounge & Garden access rooms"),
            (1, "First Floor", "Standard & Superior rooms"),
            (2, "Second Floor", "Deluxe & Executive rooms"),
            (3, "Third Floor", "Executive suites with panoramic city view"),
            (4, "Penthouse Level", "Luxury presidential suites with private terraces"),
        ]
        floor_objs = {}
        for num, name, desc in floors_data:
            f, _ = Floor.objects.get_or_create(
                floor_number=num,
                defaults={'name': name, 'description': desc}
            )
            floor_objs[num] = f

        # 4. Amenities
        amenities_data = [
            ("High-Speed Wi-Fi", "wifi", Decimal('0.00'), "Complimentary Gigabit WiFi"),
            ("Smart 4K TV", "tv", Decimal('0.00'), "55-inch Ultra HD TV with Netflix & streaming"),
            ("Air Conditioning", "snowflake", Decimal('0.00'), "Individual smart climate control"),
            ("Panoramic Ocean View", "water", Decimal('20.00'), "Floor-to-ceiling ocean balcony view"),
            ("Private Jacuzzi Tub", "hot-tub", Decimal('35.00'), "Hydrotherapy spa tub in en-suite"),
            ("Gourmet Breakfast Included", "utensils", Decimal('25.00'), "Daily chef-crafted breakfast buffet"),
            ("Premium Espresso Bar", "coffee", Decimal('10.00'), "Nespresso machine with curated coffee beans"),
            ("Private Balcony", "umbrella", Decimal('15.00'), "Furnished balcony with outdoor lounge"),
        ]
        amenity_objs = {}
        for name, icon, price, desc in amenities_data:
            a, _ = Amenity.objects.get_or_create(
                name=name,
                defaults={'icon': icon, 'price': price, 'description': desc}
            )
            amenity_objs[name] = a

        # 5. Room Types
        types_data = [
            ("Standard Single", "STD", Decimal('80.00'), 1, 0, "Single Bed", "Comfortable room designed for solo travelers and business trips."),
            ("Deluxe Double", "DLX", Decimal('130.00'), 2, 1, "Queen Bed", "Spacious room with modern furnishing and premium bedding."),
            ("Executive King", "EXEC", Decimal('195.00'), 2, 2, "King Bed", "Luxury executive suite with workstation, sofa and expansive bathroom."),
            ("Family Suite", "FAM", Decimal('260.00'), 4, 3, "2 Double Beds", "Two-room connected suite ideal for families on vacation."),
            ("Presidential Penthouse", "PRES", Decimal('450.00'), 4, 2, "Grand King + Queen", "The pinnacle of luxury with panoramic views, living room and jacuzzi."),
        ]
        type_objs = {}
        for name, code, price, adults, kids, bed, desc in types_data:
            rt, _ = RoomType.objects.get_or_create(
                name=name,
                defaults={
                    'code': code,
                    'base_price': price,
                    'max_adults': adults,
                    'max_children': kids,
                    'bed_type': bed,
                    'description': desc
                }
            )
            type_objs[name] = rt

        # 6. Rooms
        rooms_data = [
            ("101", 1, "Standard Single", Decimal('80.00'), Room.STATUS_AVAILABLE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning"]),
            ("102", 1, "Standard Single", Decimal('80.00'), Room.STATUS_AVAILABLE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning"]),
            ("103", 1, "Deluxe Double", Decimal('130.00'), Room.STATUS_AVAILABLE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Premium Espresso Bar"]),
            ("104", 1, "Deluxe Double", Decimal('130.00'), Room.STATUS_OCCUPIED, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Private Balcony"]),
            ("201", 2, "Deluxe Double", Decimal('130.00'), Room.STATUS_AVAILABLE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Panoramic Ocean View"]),
            ("202", 2, "Executive King", Decimal('195.00'), Room.STATUS_OCCUPIED, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Panoramic Ocean View", "Private Balcony"]),
            ("203", 2, "Executive King", Decimal('195.00'), Room.STATUS_CLEANING, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Gourmet Breakfast Included"]),
            ("204", 2, "Family Suite", Decimal('260.00'), Room.STATUS_AVAILABLE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Gourmet Breakfast Included", "Private Balcony"]),
            ("301", 3, "Executive King", Decimal('195.00'), Room.STATUS_MAINTENANCE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Panoramic Ocean View"]),
            ("302", 3, "Family Suite", Decimal('260.00'), Room.STATUS_AVAILABLE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Gourmet Breakfast Included"]),
            ("401", 4, "Presidential Penthouse", Decimal('450.00'), Room.STATUS_AVAILABLE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Panoramic Ocean View", "Private Jacuzzi Tub", "Gourmet Breakfast Included", "Private Balcony"]),
            ("402", 4, "Presidential Penthouse", Decimal('450.00'), Room.STATUS_AVAILABLE, ["High-Speed Wi-Fi", "Smart 4K TV", "Air Conditioning", "Panoramic Ocean View", "Private Jacuzzi Tub", "Gourmet Breakfast Included", "Private Balcony"]),
        ]

        room_objs = {}
        for r_num, f_num, t_name, price, status, am_list in rooms_data:
            r, _ = Room.objects.get_or_create(
                room_number=r_num,
                defaults={
                    'floor': floor_objs[f_num],
                    'room_type': type_objs[t_name],
                    'price_per_night': price,
                    'capacity': type_objs[t_name].max_adults + type_objs[t_name].max_children,
                    'status': status,
                    'description': f"Beautiful {t_name} on {floor_objs[f_num].name}."
                }
            )
            for a_name in am_list:
                if a_name in amenity_objs:
                    r.amenities.add(amenity_objs[a_name])
            room_objs[r_num] = r

        # 7. Services
        cat_food, _ = ServiceCategory.objects.get_or_create(name="Food & Dining", defaults={'description': 'In-room dining and culinary services'})
        cat_trans, _ = ServiceCategory.objects.get_or_create(name="Transport & Tours", defaults={'description': 'Airport transfers and sightseeing'})
        cat_spa, _ = ServiceCategory.objects.get_or_create(name="Spa & Wellness", defaults={'description': 'Massages, facials, and wellness treatments'})
        cat_laundry, _ = ServiceCategory.objects.get_or_create(name="Laundry & Valet", defaults={'description': 'Dry cleaning and clothing care'})

        services_data = [
            (cat_food, "Gourmet Breakfast Platter", Decimal('22.00'), Service.UNIT_PERSON, "Farm fresh eggs, pastries, fruit, and artisan coffee"),
            (cat_food, "Chef Room-Service Dinner", Decimal('45.00'), Service.UNIT_FIXED, "Three-course dinner delivered to room"),
            (cat_food, "Imported Vintage Wine Bottle", Decimal('65.00'), Service.UNIT_FIXED, "Château selected red/white wine"),
            (cat_trans, "VIP Airport Pick-up (Mercedes S-Class)", Decimal('55.00'), Service.UNIT_FIXED, "Private chauffeur transfer from airport"),
            (cat_trans, "City Highlight Guided Tour", Decimal('70.00'), Service.UNIT_PERSON, "Half-day guided cultural city excursion"),
            (cat_spa, "60-min Deep Tissue Massage", Decimal('90.00'), Service.UNIT_HOUR, "Therapeutic muscle tension relief massage"),
            (cat_spa, "Couples Rejuvenation Spa Package", Decimal('160.00'), Service.UNIT_FIXED, "Aromatherapy, massage, and hot stone bath"),
            (cat_laundry, "Express 4-Hour Dry Cleaning", Decimal('30.00'), Service.UNIT_FIXED, "Full suit / dress express laundering"),
        ]
        service_objs = []
        for cat, s_name, s_price, unit, s_desc in services_data:
            s, _ = Service.objects.get_or_create(
                name=s_name,
                defaults={'category': cat, 'price': s_price, 'unit_type': unit, 'description': s_desc}
            )
            service_objs.append(s)

        # 8. Guests
        guests_data = [
            ("Mr.", "Alexander", "Wright", "alexander.wright@example.com", "+1 555-8910", Guest.ID_TYPE_PASSPORT, "P98712345", "United States", True, "VIP Guest - Prefers high floor and sparkling water."),
            ("Ms.", "Elena", "Rostova", "elena.rostova@example.com", "+44 7911-123456", Guest.ID_TYPE_PASSPORT, "GB7891234", "United Kingdom", True, "VIP Guest - Late checkout requested."),
            ("Dr.", "Marcus", "Chen", "marcus.chen@example.com", "+61 400-555-666", Guest.ID_TYPE_PASSPORT, "AU4567891", "Australia", False, "Allergic to feathers; foam pillows only."),
            ("Mrs.", "Sophia", "Martinez", "sophia.martinez@example.com", "+34 600-123-456", Guest.ID_TYPE_NATIONAL_ID, "ES99887766", "Spain", False, "Travelling with toddler; requested crib."),
            ("Mr.", "Kenji", "Takahashi", "kenji.takahashi@example.com", "+81 90-1234-5678", Guest.ID_TYPE_PASSPORT, "JP12345678", "Japan", True, "VIP - Anniversary celebration."),
        ]
        guest_objs = {}
        for title, fn, ln, email, phone, id_type, gov_id, nat, vip, notes in guests_data:
            g, _ = Guest.objects.get_or_create(
                email=email,
                defaults={
                    'title': title,
                    'first_name': fn,
                    'last_name': ln,
                    'phone_number': phone,
                    'id_type': id_type,
                    'government_id': gov_id,
                    'nationality': nat,
                    'vip_status': vip,
                    'notes': notes,
                }
            )
            guest_objs[email] = g

        # 9. Active Stays & Reservations
        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
        
        # Stay 1: Checked-in guest in Room 104
        res1, _ = Reservation.objects.get_or_create(
            room=room_objs["104"],
            guest=guest_objs["alexander.wright@example.com"],
            check_in_date=today - timedelta(days=2),
            check_out_date=today + timedelta(days=3),
            defaults={
                'status': Reservation.STATUS_CHECKED_IN,
                'num_adults': 2,
                'special_requests': "Quiet room with ocean breeze.",
            }
        )
        checkin1, _ = CheckIn.objects.get_or_create(
            reservation=res1,
            defaults={
                'check_in_time': timezone.now() - timedelta(days=2),
                'keycard_number': "KEY-104-A",
                'initial_deposit': Decimal('200.00'),
                'receptionist': admin_user,
            }
        )
        inv1, _ = Invoice.objects.get_or_create(
            reservation=res1,
            defaults={'guest': res1.guest, 'due_date': res1.check_out_date}
        )
        # Add service order
        ServiceOrder.objects.get_or_create(
            reservation=res1,
            service=service_objs[0], # breakfast
            defaults={'quantity': 2, 'unit_price': service_objs[0].price, 'status': ServiceOrder.STATUS_DELIVERED}
        )
        inv1.recalculate_totals()
        inv1.save()
        # Add payment
        if not inv1.payments.exists():
            Payment.objects.create(
                invoice=inv1,
                amount=Decimal('300.00'),
                payment_method=Payment.METHOD_CREDIT_CARD,
                transaction_id="TXN-98412-VISA",
                processed_by=admin_user
            )

        # Stay 2: Checked-in guest in Room 202 (Executive King)
        res2, _ = Reservation.objects.get_or_create(
            room=room_objs["202"],
            guest=guest_objs["elena.rostova@example.com"],
            check_in_date=today - timedelta(days=1),
            check_out_date=today + timedelta(days=4),
            defaults={
                'status': Reservation.STATUS_CHECKED_IN,
                'num_adults': 2,
                'special_requests': "VIP treatment.",
            }
        )
        checkin2, _ = CheckIn.objects.get_or_create(
            reservation=res2,
            defaults={
                'check_in_time': timezone.now() - timedelta(days=1),
                'keycard_number': "KEY-202-A",
                'initial_deposit': Decimal('500.00'),
                'receptionist': admin_user,
            }
        )
        inv2, _ = Invoice.objects.get_or_create(
            reservation=res2,
            defaults={'guest': res2.guest, 'due_date': res2.check_out_date}
        )
        ServiceOrder.objects.get_or_create(
            reservation=res2,
            service=service_objs[3], # VIP airport
            defaults={'quantity': 1, 'unit_price': service_objs[3].price, 'status': ServiceOrder.STATUS_DELIVERED}
        )
        ServiceOrder.objects.get_or_create(
            reservation=res2,
            service=service_objs[5], # Massage
            defaults={'quantity': 2, 'unit_price': service_objs[5].price, 'status': ServiceOrder.STATUS_DELIVERED}
        )
        inv2.recalculate_totals()
        inv2.save()

        # Stay 3: Upcoming reservation checking in today (Room 401 Penthouse)
        res3, _ = Reservation.objects.get_or_create(
            room=room_objs["401"],
            guest=guest_objs["kenji.takahashi@example.com"],
            check_in_date=today,
            check_out_date=today + timedelta(days=5),
            defaults={
                'status': Reservation.STATUS_CONFIRMED,
                'num_adults': 2,
                'special_requests': "Anniversary champagne on arrival.",
            }
        )
        inv3, _ = Invoice.objects.get_or_create(
            reservation=res3,
            defaults={'guest': res3.guest, 'due_date': res3.check_out_date}
        )
        inv3.recalculate_totals()
        inv3.save()

        # 10. Housekeeping Task for Room 203
        HousekeepingTask.objects.get_or_create(
            room=room_objs["203"],
            task_type=HousekeepingTask.TASK_CHECKOUT,
            defaults={
                'priority': HousekeepingTask.PRIORITY_HIGH,
                'status': HousekeepingTask.STATUS_IN_PROGRESS,
                'assigned_staff': staff_map.get(StaffProfile.ROLE_HOUSEKEEPING),
                'notes': "Deep sanitize bathroom and change linens.",
            }
        )

        # 11. Maintenance Ticket for Room 301
        MaintenanceTicket.objects.get_or_create(
            room=room_objs["301"],
            title="AC Unit Leaking Water",
            defaults={
                'category': MaintenanceTicket.CATEGORY_HVAC,
                'priority': 'HIGH',
                'description': "Air conditioner indoor drainage pipe is dripping condensate.",
                'status': MaintenanceTicket.STATUS_IN_PROGRESS,
                'reported_by': admin_user,
                'assigned_to': staff_map.get(StaffProfile.ROLE_MAINTENANCE),
                'estimated_cost': Decimal('75.00'),
            }
        )

        # 12. Contact Messages
        ContactMessage.objects.get_or_create(
            email="event.planner@corporate.org",
            subject="Conference Room & 20-Room Booking Inquiry",
            defaults={
                'name': "Catherine Holmes",
                'phone': "+1 555-3344",
                'message': "Hello, we are planning a 3-day executive summit in November and would like a quote for 20 rooms plus catering.",
                'status': ContactMessage.STATUS_NEW,
            }
        )

        self.stdout.write(self.style.SUCCESS("✓ All sample data seeded successfully!"))
        self.stdout.write(self.style.SUCCESS("--- Admin Credentials: admin / admin123 ---"))
