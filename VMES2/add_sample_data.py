import os
import sys

import django

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vmes2.settings")
django.setup()

from datetime import date, time, timedelta

from django.contrib.auth.models import User
from website.models import (
    SystemActivity,
    Vehicle,
    VehicleEntry,
    VehicleType,
    VisitorEntry,
)


def create_sample_data():
    print("=" * 60)
    print("VMES II - Adding Sample Data")
    print("=" * 60)

    print("\n[1/5] Creating vehicle types...")
    vehicle_types = [
        ("Car", "Standard passenger car"),
        ("Motorcycle", "Two-wheel motor vehicle"),
        ("Van", "Commercial van or minivan"),
        ("Bus", "Public or private bus"),
        ("Truck", "Light or heavy truck"),
        ("Bicycle", "Pedal-powered bicycle"),
        ("Tricycle", "Three-wheel vehicle"),
    ]

    created_types = {}
    for name, desc in vehicle_types:
        vtype, created = VehicleType.objects.get_or_create(
            name=name, defaults={"description": desc}
        )
        created_types[name] = vtype
        status = "✓ Created" if created else "○ Exists"
        print(f"  {status}: {name}")

    print("\n[2/5] Creating users...")
    users_data = [
        ("admin", "admin@vmes.com", "admin123", True, True),
        ("guard1", "guard1@vmes.com", "guard123", True, False),
        ("guard2", "guard2@vmes.com", "guard123", True, False),
        ("owner1", "owner1@test.com", "owner123", False, False),
        ("owner2", "owner2@test.com", "owner123", False, False),
        ("owner3", "owner3@test.com", "owner123", False, False),
    ]

    created_users = {}
    for username, email, password, is_staff, is_superuser in users_data:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "is_staff": is_staff,
                "is_superuser": is_superuser,
            },
        )
        if created:
            user.set_password(password)
            user.save()
        created_users[username] = user
        role = "Admin" if is_superuser else ("Guard" if is_staff else "Owner")
        status = "✓ Created" if created else "○ Exists"
        print(f"  {status}: {username} ({role}) - Password: {password}")

    print("\n[3/5] Creating vehicles...")
    vehicles_data = [
        ("RFID001", "ABC-1234", "Car", "Toyota", "Camry", "Blue", 2020, "owner1"),
        ("RFID002", "XYZ-5678", "Van", "Ford", "Transit", "White", 2019, "owner1"),
        ("RFID003", "DEF-9012", "Motorcycle", "Honda", "CBR", "Red", 2021, "owner2"),
        ("RFID004", "GHI-3456", "Car", "Honda", "Civic", "Black", 2022, "owner2"),
        (
            "RFID005",
            "JKL-7890",
            "Bus",
            "Mercedes",
            "Sprinter",
            "Yellow",
            2018,
            "owner3",
        ),
        ("RFID006", "MNO-2468", "Truck", "Isuzu", "Forward", "White", 2020, "owner3"),
        ("RFID007", "PQR-1357", "Car", "Nissan", "Altima", "Silver", 2021, "owner1"),
        (
            "RFID008",
            "STU-9753",
            "Motorcycle",
            "Yamaha",
            "MT-07",
            "Blue",
            2022,
            "owner2",
        ),
    ]

    created_vehicles = []
    for rfid, plate, vtype, brand, model, color, year, owner_username in vehicles_data:
        vehicle, created = Vehicle.objects.get_or_create(
            RFID_tag=rfid,
            defaults={
                "plate_number": plate,
                "vehicle_type": created_types[vtype],
                "brand": brand,
                "model": model,
                "color": color,
                "year_manufactured": year,
                "owner": created_users[owner_username],
                "is_active": True,
            },
        )
        created_vehicles.append(vehicle)
        status = "✓ Created" if created else "○ Exists"
        print(f"  {status}: {plate} - {brand} {model} ({vtype})")

    print("\n[4/5] Creating vehicle entries...")
    today = date.today()
    yesterday = today - timedelta(days=1)

    entries_data = [
        (created_vehicles[0], today, time(8, 30), None, "Main Gate", "guard1"),
        (created_vehicles[1], today, time(9, 15), time(11, 45), "Main Gate", "guard1"),
        (created_vehicles[2], today, time(10, 0), None, "Side Gate", "guard2"),
        (created_vehicles[3], today, time(11, 30), time(14, 20), "Main Gate", "guard2"),
        (created_vehicles[4], today, time(13, 0), None, "Main Gate", "guard1"),
        (
            created_vehicles[5],
            yesterday,
            time(7, 0),
            time(17, 30),
            "Main Gate",
            "guard1",
        ),
        (
            created_vehicles[6],
            yesterday,
            time(8, 0),
            time(16, 0),
            "Side Gate",
            "guard2",
        ),
        (
            created_vehicles[7],
            yesterday,
            time(9, 30),
            time(15, 45),
            "Main Gate",
            "guard1",
        ),
    ]

    for vehicle, entry_date, time_in, time_out, gate, guard_username in entries_data:
        entry, created = VehicleEntry.objects.get_or_create(
            vehicle=vehicle,
            entry_date=entry_date,
            time_in=time_in,
            defaults={
                "time_out": time_out,
                "gate_used": gate,
                "guard_on_duty": created_users[guard_username],
                "notes": "Sample entry for testing",
            },
        )
        status = "✓ Created" if created else "○ Exists"
        time_out_str = time_out.strftime("%H:%M") if time_out else "Still inside"
        print(
            f"  {status}: {vehicle.plate_number} - {entry_date} {time_in.strftime('%H:%M')} → {time_out_str}"
        )

    print("\n[5/5] Creating system activities...")
    activities = [
        ("admin", "LOGIN", "Admin user logged in"),
        ("guard1", "LOGIN", "Guard 1 logged in"),
        (
            "guard1",
            "VEHICLE_ENTRY",
            f"Vehicle {created_vehicles[0].plate_number} entered",
        ),
        ("guard2", "LOGIN", "Guard 2 logged in"),
        (
            "guard2",
            "VEHICLE_EXIT",
            f"Vehicle {created_vehicles[1].plate_number} exited",
        ),
        ("admin", "USER_STATUS_CHANGE", "User owner1 status changed"),
    ]

    for username, action_type, description in activities:
        activity, created = SystemActivity.objects.get_or_create(
            user=created_users[username],
            action_type=action_type,
            description=description,
            defaults={"ip_address": "127.0.0.1"},
        )
        status = "✓ Created" if created else "○ Exists"
        print(f"  {status}: {username} - {action_type}")

    print("\n" + "=" * 60)
    print("✅ Sample Data Added Successfully!")
    print("=" * 60)
    print(f"\n📊 Summary:")
    print(f"  • Vehicle Types: {VehicleType.objects.count()}")
    print(f"  • Users: {User.objects.count()}")
    print(f"  • Vehicles: {Vehicle.objects.count()}")
    print(f"  • Vehicle Entries: {VehicleEntry.objects.count()}")
    print(f"  • System Activities: {SystemActivity.objects.count()}")

    print(
        f"\n🚗 Vehicles Inside Now: {VehicleEntry.objects.filter(time_out__isnull=True).count()}"
    )
    print(
        f"📅 Today's Entries: {VehicleEntry.objects.filter(entry_date=today).count()}"
    )

    print("\n🔑 Login Credentials:")
    print("  Admin:  username='admin'  password='admin123'")
    print("  Guard1: username='guard1' password='guard123'")
    print("  Guard2: username='guard2' password='guard123'")
    print("  Owner1: username='owner1' password='owner123'")

    print("\n🌐 Access the system:")
    print("  http://127.0.0.1:8000/")
    print("  http://127.0.0.1:8000/admin/")

    print("\n✨ All done! You can now test the system with real data.")
    print("=" * 60)


if __name__ == "__main__":
    try:
        create_sample_data()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
