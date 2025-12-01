from django.contrib import admin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import VehicleType, Vehicle, VehicleRegistration, VisitorEntry, VehicleEntry, SystemActivity

class EnhancedUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff', 'date_joined')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    readonly_fields = ('date_joined', 'last_login')

@admin.register(VehicleType)
class VehicleTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('created_at',)

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'RFID_tag', 'vehicle_type', 'brand', 'model', 'color', 'year_manufactured', 'owner', 'is_active')
    list_filter = ('vehicle_type', 'brand', 'color', 'year_manufactured', 'is_active', 'date_registered')
    search_fields = ('plate_number', 'RFID_tag', 'brand', 'model', 'owner__username', 'owner__first_name', 'owner__last_name')
    list_editable = ('is_active',)
    
    fieldsets = (
        ('Vehicle Information', {
            'fields': ('RFID_tag', 'plate_number', 'vehicle_type', 'brand', 'model', 'color', 'year_manufactured')
        }),
        ('Owner & Status', {
            'fields': ('owner', 'is_active')
        }),
    )

@admin.register(VehicleRegistration)
class VehicleRegistrationAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'registration_date', 'expiry_date', 'registration_fee', 'status_display', 'is_renewed')
    list_filter = ('registration_date', 'expiry_date', 'is_renewed')
    search_fields = ('vehicle__plate_number', 'vehicle__owner__username')
    date_hierarchy = 'registration_date'
    
    def status_display(self, obj):
        if obj.is_expired:
            return format_html('<span style="color: red; font-weight: bold;">EXPIRED</span>')
        elif obj.days_until_expiry <= 30:
            return format_html('<span style="color: orange; font-weight: bold;">EXPIRES SOON ({} days)</span>', obj.days_until_expiry)
        else:
            return format_html('<span style="color: green; font-weight: bold;">VALID ({} days left)</span>', obj.days_until_expiry)
    status_display.short_description = 'Status'

@admin.register(VisitorEntry)
class VisitorEntryAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'contact_number', 'vehicle_plate', 'purpose_short', 'visit_date', 'time_in', 'time_out', 'status_display')
    list_filter = ('visit_date', 'logged_by')
    search_fields = ('first_name', 'last_name', 'contact_number', 'vehicle_plate', 'purpose_of_visit')
    date_hierarchy = 'visit_date'
    
    fieldsets = (
        ('Visitor Information', {
            'fields': ('first_name', 'middle_name', 'last_name', 'contact_number', 'email')
        }),
        ('Visit Details', {
            'fields': ('vehicle_plate', 'purpose_of_visit', 'time_out')
        }),
        ('System Info', {
            'fields': ('logged_by', 'checked_out_by'),
            'classes': ('collapse',)
        }),
    )
    
    def purpose_short(self, obj):
        return obj.purpose_of_visit[:50] + "..." if len(obj.purpose_of_visit) > 50 else obj.purpose_of_visit
    purpose_short.short_description = 'Purpose'
    
    def status_display(self, obj):
        if obj.is_still_inside:
            return format_html('<span style="color: orange; font-weight: bold;">INSIDE</span>')
        else:
            return format_html('<span style="color: green; font-weight: bold;">CHECKED OUT</span>')
    status_display.short_description = 'Status'

@admin.register(VehicleEntry)
class VehicleEntryAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'entry_date', 'time_in', 'time_out', 'gate_used', 'guard_on_duty', 'duration_display')
    list_filter = ('entry_date', 'gate_used', 'guard_on_duty')
    search_fields = ('vehicle__plate_number', 'vehicle__owner__username', 'notes')
    date_hierarchy = 'entry_date'
    
    def duration_display(self, obj):
        duration = obj.duration_inside
        if duration:
            hours, remainder = divmod(duration.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            return f"{hours}h {minutes}m"
        return "Still Inside"
    duration_display.short_description = 'Duration'

@admin.register(SystemActivity)
class SystemActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'action_type', 'description_short', 'timestamp', 'ip_address')
    list_filter = ('action_type', 'timestamp', 'user')
    search_fields = ('user__username', 'action_type', 'description')
    date_hierarchy = 'timestamp'
    readonly_fields = ('user', 'action_type', 'description', 'timestamp', 'ip_address')
    
    def description_short(self, obj):
        return obj.description[:100] + "..." if len(obj.description) > 100 else obj.description
    description_short.short_description = 'Description'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

admin.site.unregister(User)
admin.site.register(User, EnhancedUserAdmin)

admin.site.site_header = "VMES 2"
admin.site.site_title = "VMES 2"
admin.site.index_title = "Welcome to VMES 2"
