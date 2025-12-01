import json
from datetime import date, datetime

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import redirect, render

from .models import (
    SystemActivity,
    Vehicle,
    VehicleEntry,
    VehicleType,
    VisitorEntry,
)


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if not username or not password:
            messages.error(request, "Please provide both username and password.")
            return render(request, "login.html")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            if not user.is_active:
                messages.error(request, "This account has been deactivated.")
                return render(request, "login.html")

            login(request, user)

            SystemActivity.objects.create(
                user=user,
                action_type="LOGIN",
                description=f"User {user.username} logged in",
                ip_address=get_client_ip(request),
            )

            if user.is_superuser or user.is_staff:
                return redirect("dashboard")
            else:
                return redirect("dashboard")
        else:
            messages.error(request, "Invalid credentials, please try again.")

    return render(request, "login.html")


def logout_view(request):
    if request.user.is_authenticated:
        SystemActivity.objects.create(
            user=request.user,
            action_type="LOGOUT",
            description=f"User {request.user.username} logged out",
            ip_address=get_client_ip(request),
        )

    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect("login")


@login_required
def dashboard_view(request):
    today = date.today()

    total_users = User.objects.count()
    total_vehicles = Vehicle.objects.count()
    active_vehicles = Vehicle.objects.filter(is_active=True).count()

    today_entries = VehicleEntry.objects.filter(entry_date=today).count()
    today_visitors = VisitorEntry.objects.filter(visit_date=today).count()

    vehicles_inside = VehicleEntry.objects.filter(time_out__isnull=True).count()
    visitors_inside = VisitorEntry.objects.filter(time_out__isnull=True).count()

    recent_entries = VehicleEntry.objects.select_related(
        "vehicle", "vehicle__vehicle_type", "guard_on_duty"
    ).order_by("-entry_date", "-time_in")[:5]

    recent_activities = SystemActivity.objects.select_related("user").order_by(
        "-timestamp"
    )[:10]

    context = {
        "total_users": total_users,
        "total_vehicles": total_vehicles,
        "active_vehicles": active_vehicles,
        "today_entries": today_entries,
        "today_visitors": today_visitors,
        "vehicles_inside": vehicles_inside,
        "visitors_inside": visitors_inside,
        "recent_entries": recent_entries,
        "recent_activities": recent_activities,
        "current_page": "dashboard",
    }

    return render(request, "dashboard.html", context)


@login_required
def users_view(request):
    search_query = request.GET.get("search", "")
    status_filter = request.GET.get("status", "")

    users = User.objects.all()

    if search_query:
        users = (
            users.filter(username__icontains=search_query)
            | users.filter(email__icontains=search_query)
            | users.filter(first_name__icontains=search_query)
            | users.filter(last_name__icontains=search_query)
        )

    if status_filter == "active":
        users = users.filter(is_active=True)
    elif status_filter == "inactive":
        users = users.filter(is_active=False)
    elif status_filter == "staff":
        users = users.filter(is_staff=True)

    users = users.order_by("-date_joined")

    paginator = Paginator(users, 10)
    page = request.GET.get("page")
    users_page = paginator.get_page(page)

    context = {
        "users": users_page,
        "search_query": search_query,
        "status_filter": status_filter,
        "total_users": User.objects.count(),
        "active_users": User.objects.filter(is_active=True).count(),
        "inactive_users": User.objects.filter(is_active=False).count(),
        "staff_users": User.objects.filter(is_staff=True).count(),
        "current_page": "users",
    }

    return render(request, "users.html", context)


@login_required
def vehicles_view(request):
    today = date.today()
    search_query = request.GET.get("search", "")
    type_filter = request.GET.get("type", "")
    status_filter = request.GET.get("status", "")

    vehicles = Vehicle.objects.select_related("vehicle_type", "owner").all()

    if search_query:
        vehicles = vehicles.filter(
            plate_number__icontains=search_query
        ) | vehicles.filter(RFID_tag__icontains=search_query)

    if type_filter:
        vehicles = vehicles.filter(vehicle_type__name=type_filter)

    if status_filter == "active":
        vehicles = vehicles.filter(is_active=True)
    elif status_filter == "inactive":
        vehicles = vehicles.filter(is_active=False)

    vehicles = vehicles.order_by("-date_registered")

    vehicle_types = VehicleType.objects.all()

    paginator = Paginator(vehicles, 10)
    page = request.GET.get("page")
    vehicles_page = paginator.get_page(page)

    context = {
        "vehicles": vehicles_page,
        "vehicle_types": vehicle_types,
        "search_query": search_query,
        "type_filter": type_filter,
        "status_filter": status_filter,
        "total_vehicles": Vehicle.objects.count(),
        "active_vehicles": Vehicle.objects.filter(is_active=True).count(),
        "registered_today": Vehicle.objects.filter(date_registered__date=today).count(),
        "current_page": "vehicles",
    }

    return render(request, "vehicles.html", context)


@login_required
def logs_view(request):
    date_filter = request.GET.get("date", "")
    type_filter = request.GET.get("type", "")

    vehicle_entries = VehicleEntry.objects.select_related(
        "vehicle", "vehicle__vehicle_type", "guard_on_duty"
    ).all()

    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, "%Y-%m-%d").date()
            vehicle_entries = vehicle_entries.filter(entry_date=filter_date)
        except ValueError:
            pass

    vehicle_entries = vehicle_entries.order_by("-entry_date", "-time_in")

    system_activities = SystemActivity.objects.select_related("user").all()

    if type_filter:
        system_activities = system_activities.filter(action_type__icontains=type_filter)

    system_activities = system_activities.order_by("-timestamp")[:50]

    paginator = Paginator(vehicle_entries, 15)
    page = request.GET.get("page")
    entries_page = paginator.get_page(page)

    today = date.today()

    context = {
        "entries": entries_page,
        "activities": system_activities,
        "date_filter": date_filter,
        "type_filter": type_filter,
        "total_logs": VehicleEntry.objects.count(),
        "today_logs": VehicleEntry.objects.filter(entry_date=today).count(),
        "vehicles_inside": VehicleEntry.objects.filter(time_out__isnull=True).count(),
        "current_page": "logs",
    }

    return render(request, "logs.html", context)


@login_required
def api_dashboard_stats(request):
    today = date.today()

    stats = {
        "total_users": User.objects.count(),
        "active_users": User.objects.filter(is_active=True).count(),
        "staff_users": User.objects.filter(is_staff=True).count(),
        "new_users_today": User.objects.filter(date_joined__date=today).count(),
        "total_vehicles": Vehicle.objects.count(),
        "active_vehicles": Vehicle.objects.filter(is_active=True).count(),
        "today_entries": VehicleEntry.objects.filter(entry_date=today).count(),
        "today_visitors": VisitorEntry.objects.filter(visit_date=today).count(),
        "vehicles_inside": VehicleEntry.objects.filter(time_out__isnull=True).count(),
        "visitors_inside": VisitorEntry.objects.filter(time_out__isnull=True).count(),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    return JsonResponse(stats)


@login_required
def user_toggle_status(request, user_id):
    if not (request.user.is_superuser or request.user.is_staff):
        return JsonResponse({"success": False, "message": "Permission denied"})

    try:
        user = User.objects.get(id=user_id)
        user.is_active = not user.is_active
        user.save()

        SystemActivity.objects.create(
            user=request.user,
            action_type="USER_STATUS_CHANGE",
            description=f"User {user.username} status changed to {'active' if user.is_active else 'inactive'}",
            ip_address=get_client_ip(request),
        )

        status = "activated" if user.is_active else "deactivated"
        return JsonResponse(
            {
                "success": True,
                "message": f"User {user.username} has been {status}",
                "new_status": user.is_active,
            }
        )
    except User.DoesNotExist:
        return JsonResponse({"success": False, "message": "User not found"})


@login_required
def vehicle_entry(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            plate_number = data.get("plate_number")
            rfid_tag = data.get("rfid_tag")
            gate = data.get("gate", "Main Gate")
            notes = data.get("notes", "")

            if not plate_number and not rfid_tag:
                return JsonResponse(
                    {"success": False, "message": "Plate number or RFID tag required"},
                    status=400,
                )

            if plate_number:
                vehicle = Vehicle.objects.filter(
                    plate_number=plate_number, is_active=True
                ).first()
            elif rfid_tag:
                vehicle = Vehicle.objects.filter(
                    RFID_tag=rfid_tag, is_active=True
                ).first()
            else:
                vehicle = None

            if not vehicle:
                return JsonResponse(
                    {"success": False, "message": "Vehicle not found or inactive"},
                    status=404,
                )

            today = date.today()
            existing_entry = VehicleEntry.objects.filter(
                vehicle=vehicle, entry_date=today, time_out__isnull=True
            ).first()

            if existing_entry:
                return JsonResponse(
                    {
                        "success": False,
                        "message": "Vehicle already has an open entry today",
                    },
                    status=400,
                )

            entry = VehicleEntry.objects.create(
                vehicle=vehicle, gate_used=gate, guard_on_duty=request.user, notes=notes
            )

            SystemActivity.objects.create(
                user=request.user,
                action_type="VEHICLE_ENTRY",
                description=f"Vehicle {vehicle.plate_number} entered at {gate}",
                ip_address=get_client_ip(request),
            )

            return JsonResponse(
                {
                    "success": True,
                    "message": "Vehicle entry logged successfully",
                    "entry_id": entry.entry_id,
                    "vehicle": {
                        "plate_number": vehicle.plate_number,
                        "type": vehicle.vehicle_type.name,
                        "brand": vehicle.brand,
                        "model": vehicle.model,
                    },
                }
            )

        except Exception as e:
            return JsonResponse({"success": False, "message": str(e)}, status=500)

    return JsonResponse(
        {"success": False, "message": "Invalid request method"}, status=405
    )


@login_required
def vehicle_exit(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            plate_number = data.get("plate_number")
            rfid_tag = data.get("rfid_tag")

            if not plate_number and not rfid_tag:
                return JsonResponse(
                    {"success": False, "message": "Plate number or RFID tag required"},
                    status=400,
                )

            today = date.today()

            if plate_number:
                entry = VehicleEntry.objects.filter(
                    vehicle__plate_number=plate_number,
                    entry_date=today,
                    time_out__isnull=True,
                ).first()
            elif rfid_tag:
                entry = VehicleEntry.objects.filter(
                    vehicle__RFID_tag=rfid_tag, entry_date=today, time_out__isnull=True
                ).first()
            else:
                entry = None

            if not entry:
                return JsonResponse(
                    {
                        "success": False,
                        "message": "No open entry found for this vehicle today",
                    },
                    status=404,
                )

            entry.time_out = datetime.now().time()
            entry.save()

            SystemActivity.objects.create(
                user=request.user,
                action_type="VEHICLE_EXIT",
                description=f"Vehicle {entry.vehicle.plate_number} exited",
                ip_address=get_client_ip(request),
            )

            return JsonResponse(
                {
                    "success": True,
                    "message": "Vehicle exit logged successfully",
                    "entry_id": entry.entry_id,
                    "duration": str(entry.duration_inside)
                    if entry.duration_inside
                    else None,
                }
            )

        except Exception as e:
            return JsonResponse({"success": False, "message": str(e)}, status=500)

    return JsonResponse(
        {"success": False, "message": "Invalid request method"}, status=405
    )


def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip
