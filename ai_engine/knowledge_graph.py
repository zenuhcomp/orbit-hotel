"""
Hospitality Knowledge Graph Engine
Connects all entities in the hotel ecosystem into a traversable semantic graph.
Enables multi-hop AI reasoning across Guests, Stays, Rooms, Assets, Staff, Tasks, and Revenue.
"""

from django.utils import timezone
from decimal import Decimal


class HospitalityKnowledgeGraph:
    """
    Semantic Knowledge Graph query engine for the AI Ecosystem.
    """

    @classmethod
    def get_global_graph_data(cls, property_id=None):
        """
        Builds a full graph JSON structure (nodes & links) suitable for D3 / Vis.js visualization.
        """
        from guest.models import Guest
        from room.models import Room, RoomType, Floor
        from main.models import Reservation
        from operations.models import HousekeepingTask, MaintenanceTicket, StaffProfile, Invoice

        nodes = []
        links = []
        node_ids = set()

        def add_node(node_id, label, category, details=None, icon=None, status='normal'):
            if node_id not in node_ids:
                nodes.append({
                    'id': str(node_id),
                    'label': str(label),
                    'category': category,
                    'details': details or {},
                    'icon': icon or 'fa-circle',
                    'status': status
                })
                node_ids.add(node_id)

        def add_link(source_id, target_id, relation, weight=1):
            if source_id in node_ids and target_id in node_ids:
                links.append({
                    'source': str(source_id),
                    'target': str(target_id),
                    'relation': relation,
                    'weight': weight
                })

        # 1. Properties & Rooms
        rooms = Room.objects.select_related('room_type', 'floor').all()[:25]
        for r in rooms:
            room_node_id = f"room_{r.id}"
            add_node(
                room_node_id,
                f"Room {r.room_number}",
                'ROOM',
                details={'type': r.room_type.name, 'rate': str(r.price_per_night), 'status': r.status},
                icon='fa-door-open',
                status='warning' if r.status in [Room.STATUS_CLEANING, Room.STATUS_MAINTENANCE] else 'normal'
            )

            # Floor Node
            if r.floor:
                floor_node_id = f"floor_{r.floor.id}"
                add_node(floor_node_id, r.floor.name, 'FLOOR', details={'number': r.floor.floor_number}, icon='fa-layer-group')
                add_link(room_node_id, floor_node_id, 'LOCATED_ON')

        # 2. Guests & Active Stays
        active_reservations = Reservation.objects.select_related('guest', 'room').order_by('-id')[:20]
        for res in active_reservations:
            res_node_id = f"res_{res.id}"
            guest_node_id = f"guest_{res.guest.id}"
            room_node_id = f"room_{res.room.id}"

            add_node(
                guest_node_id,
                res.guest.get_full_name(),
                'GUEST',
                details={'vip': res.guest.vip_status, 'email': res.guest.email, 'nationality': res.guest.nationality},
                icon='fa-crown' if res.guest.vip_status else 'fa-user',
                status='vip' if res.guest.vip_status else 'normal'
            )

            add_node(
                res_node_id,
                f"Booking #{res.id}",
                'RESERVATION',
                details={'status': res.status, 'check_in': str(res.check_in_date), 'check_out': str(res.check_out_date)},
                icon='fa-calendar-check'
            )

            add_link(guest_node_id, res_node_id, 'HAS_BOOKING')
            if room_node_id in node_ids:
                add_link(res_node_id, room_node_id, 'ASSIGNED_ROOM')

            # Link to Invoice if exists
            if hasattr(res, 'invoice'):
                inv = res.invoice
                inv_node_id = f"inv_{inv.id}"
                add_node(
                    inv_node_id,
                    inv.invoice_number,
                    'INVOICE',
                    details={'total': str(inv.total_amount), 'balance': str(inv.balance_due), 'status': inv.status},
                    icon='fa-file-invoice-dollar'
                )
                add_link(res_node_id, inv_node_id, 'BILLED_TO')

        # 3. Staff & Operational Tasks
        tasks = HousekeepingTask.objects.select_related('room', 'assigned_staff__user').all()[:15]
        for t in tasks:
            task_node_id = f"hktask_{t.id}"
            room_node_id = f"room_{t.room.id}"
            add_node(
                task_node_id,
                f"Cleaning: {t.get_task_type_display()}",
                'TASK',
                details={'status': t.status, 'priority': t.priority},
                icon='fa-broom',
                status='warning' if t.status != HousekeepingTask.STATUS_COMPLETED else 'normal'
            )
            if room_node_id in node_ids:
                add_link(task_node_id, room_node_id, 'CLEANS')

            if t.assigned_staff:
                staff_node_id = f"staff_{t.assigned_staff.id}"
                add_node(
                    staff_node_id,
                    t.assigned_staff.user.get_full_name() or t.assigned_staff.user.username,
                    'STAFF',
                    details={'role': t.assigned_staff.get_role_display(), 'dept': t.assigned_staff.department},
                    icon='fa-user-nurse'
                )
                add_link(staff_node_id, task_node_id, 'ASSIGNED_TO')

        # 4. Maintenance Tickets
        tickets = MaintenanceTicket.objects.select_related('room', 'assigned_to__user').all()[:10]
        for m in tickets:
            ticket_node_id = f"maint_{m.id}"
            room_node_id = f"room_{m.room.id}"
            add_node(
                ticket_node_id,
                f"Repair: {m.title[:20]}",
                'MAINTENANCE',
                details={'category': m.category, 'status': m.status, 'priority': m.priority},
                icon='fa-wrench',
                status='critical' if m.priority == 'CRITICAL' else 'warning'
            )
            if room_node_id in node_ids:
                add_link(ticket_node_id, room_node_id, 'REPAIRS_IN')

            if m.assigned_to:
                staff_node_id = f"staff_{m.assigned_to.id}"
                add_node(
                    staff_node_id,
                    m.assigned_to.user.get_full_name() or m.assigned_to.user.username,
                    'STAFF',
                    details={'role': m.assigned_to.get_role_display()},
                    icon='fa-user-gear'
                )
                add_link(staff_node_id, ticket_node_id, 'FIXES')

        return {
            'nodes': nodes,
            'links': links,
            'stats': {
                'total_nodes': len(nodes),
                'total_links': len(links),
                'categories': list(set(n['category'] for n in nodes))
            }
        }

    @classmethod
    def get_guest_360_graph(cls, guest_id):
        """
        Retrieves complete multi-hop context for an individual guest.
        """
        from guest.models import Guest
        try:
            guest = Guest.objects.get(id=guest_id)
        except Guest.DoesNotExist:
            return None

        reservations = guest.reservations.select_related('room__room_type', 'invoice').order_by('-check_in_date')
        
        stay_history = []
        total_spend = Decimal('0.00')
        room_preferences = {}

        for res in reservations:
            stay_info = {
                'reservation_id': res.id,
                'room_number': res.room.room_number,
                'room_type': res.room.room_type.name,
                'check_in': str(res.check_in_date),
                'check_out': str(res.check_out_date),
                'status': res.status,
                'total_cost': str(res.estimated_total)
            }
            if hasattr(res, 'invoice'):
                total_spend += res.invoice.total_amount
            stay_history.append(stay_info)
            room_preferences[res.room.room_type.name] = room_preferences.get(res.room.room_type.name, 0) + 1

        favorite_room_type = max(room_preferences.items(), key=lambda x: x[1])[0] if room_preferences else "Standard"

        return {
            'guest_id': guest.id,
            'full_name': guest.get_full_name(),
            'email': guest.email,
            'phone': guest.phone_number,
            'vip_status': guest.vip_status,
            'nationality': guest.nationality,
            'notes': guest.notes,
            'total_stays': len(stay_history),
            'total_lifetime_spend': str(total_spend),
            'favorite_room_type': favorite_room_type,
            'stay_history': stay_history,
        }

    @classmethod
    def get_room_digital_twin(cls, room_id):
        """
        Returns full operational state, active guest, smart devices, and tasks for a room.
        """
        from room.models import Room
        from main.models import Reservation
        try:
            room = Room.objects.select_related('room_type', 'floor').get(id=room_id)
        except Room.DoesNotExist:
            return None

        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
        active_res = room.reservations.filter(
            check_in_date__lte=today,
            check_out_date__gte=today,
            status__in=[Reservation.STATUS_CONFIRMED, Reservation.STATUS_CHECKED_IN]
        ).select_related('guest').first()

        recent_hk = room.housekeeping_tasks.order_by('-created_at')[:3]
        recent_mnt = room.maintenance_tickets.order_by('-created_at')[:3]

        return {
            'room_id': room.id,
            'room_number': room.room_number,
            'floor': room.floor.name if room.floor else "Ground",
            'type': room.room_type.name,
            'status': room.status,
            'nightly_rate': str(room.price_per_night),
            'amenities': room.get_amenities_list(),
            'active_guest': {
                'name': active_res.guest.get_full_name(),
                'vip': active_res.guest.vip_status,
                'check_out': str(active_res.check_out_date)
            } if active_res else None,
            'recent_housekeeping': [
                {'type': h.get_task_type_display(), 'status': h.status, 'date': str(h.scheduled_date)}
                for h in recent_hk
            ],
            'recent_maintenance': [
                {'title': m.title, 'category': m.category, 'status': m.status, 'priority': m.priority}
                for m in recent_mnt
            ]
        }
