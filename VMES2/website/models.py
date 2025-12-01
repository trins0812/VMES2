from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class VehicleType(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class Vehicle(models.Model):
    RFID_tag = models.CharField(max_length=50, unique=True, primary_key=True)
    plate_number = models.CharField(max_length=50, unique=True)
    vehicle_type = models.ForeignKey(VehicleType, on_delete=models.CASCADE)
    brand = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    color = models.CharField(max_length=30)
    year_manufactured = models.IntegerField()
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_vehicles')
    is_active = models.BooleanField(default=True)
    date_registered = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.plate_number} - {self.brand} {self.model}"

class VehicleRegistration(models.Model):
    vehicle = models.OneToOneField(Vehicle, on_delete=models.CASCADE, primary_key=True)
    registration_date = models.DateField(auto_now_add=True)
    expiry_date = models.DateField()
    registration_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_renewed = models.BooleanField(default=False)
    
    @property
    def is_expired(self):
        from datetime import date
        return date.today() > self.expiry_date
    
    @property
    def days_until_expiry(self):
        from datetime import date
        delta = self.expiry_date - date.today()
        return delta.days
    
    def __str__(self):
        return f"Registration for {self.vehicle.plate_number}"

class VisitorEntry(models.Model):
    visitor_id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    vehicle_plate = models.CharField(max_length=50, blank=True, null=True)
    purpose_of_visit = models.TextField()
    visit_date = models.DateField(auto_now_add=True)
    time_in = models.TimeField(auto_now_add=True)
    time_out = models.TimeField(blank=True, null=True)
    logged_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='visitor_entries')
    checked_out_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='visitor_checkouts')
    
    @property
    def full_name(self):
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"
    
    @property
    def is_still_inside(self):
        return self.time_out is None
    
    def __str__(self):
        return f"{self.full_name} - {self.visit_date}"

class VehicleEntry(models.Model):
    entry_id = models.AutoField(primary_key=True)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    entry_date = models.DateField(auto_now_add=True)
    time_in = models.TimeField(auto_now_add=True)
    time_out = models.TimeField(blank=True, null=True)
    gate_used = models.CharField(max_length=20, default='Main Gate')
    guard_on_duty = models.ForeignKey(User, on_delete=models.CASCADE)
    notes = models.TextField(blank=True, null=True)
    
    @property
    def duration_inside(self):
        if self.time_out:
            from datetime import datetime, timedelta
            time_in = datetime.combine(self.entry_date, self.time_in)
            time_out = datetime.combine(self.entry_date, self.time_out)
            if time_out < time_in:
                time_out += timedelta(days=1)
            return time_out - time_in
        return None
    
    def __str__(self):
        return f"{self.vehicle.plate_number} - {self.entry_date}"

class SystemActivity(models.Model):
    activity_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=100)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = 'System Activities'
    
    def __str__(self):
        return f"{self.user.username} - {self.action_type} - {self.timestamp}"
