from django.db import models
from django.conf import settings 
from django.contrib.auth.models import BaseUserManager
from django.contrib.auth.models import AbstractUser
# Create your models here.


class UserManager(BaseUserManager):
    def create_user(self, username, email=None, password=None, **extra_fields):
        if not username:
            raise ValueError("The Username must be set")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password) 
        user.save(using=self._db)
        return user

class User(AbstractUser):
    ROLES = (
        ('salesman', 'salesman'),
        ('technical', 'technical'),
        ('admin',' admin'),
    )
    role = models.CharField(max_length=20, choices = ROLES)


class Address(models.Model):
    region = models.CharField(max_length=50)
    city = models.CharField(max_length=50)
    zone = models.CharField(max_length=50)
    wereda = models.CharField(max_length=50)
    kebele = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.region} - {self.city} - {self.kebele}"

class Bts(models.Model):
    address = models.OneToOneField(Address, on_delete=models.CASCADE, related_name="bts")
    bts_code = models.CharField(max_length=20, unique=True)
    total_capacity = models.IntegerField()        
    remaining_capacity = models.IntegerField()    

    def save(self, *args, **kwargs):
        if not self.pk:  
            self.remaining_capacity = self.total_capacity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"BTS {self.bts_code} ({self.address.city})"


class BandWidthPlan(models.Model):
    CUSTOMER_TYPE_CHOICES = (
        ('enterprise', 'Enterprise'),
        ('residential', 'Residential'),
    )

    name = models.CharField(max_length=50)
    speed = models.IntegerField()    
    price = models.DecimalField(max_digits=8, decimal_places=2)
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPE_CHOICES)

    def __str__(self):
        return f"{self.name} ({self.customer_type}) - {self.speed} Mbps @ {self.price} ETB"

class Customer(models.Model):
    BUSINEES_TYPE_CHOICES = (
        ('enterprise', 'enterprise'),
        ('residential', 'residential'),
    )
    RESIDENTIAL_PACHAGE_CHOICES = (
        ('premium', 'premium'),
        ('golden', 'golden'),
        ('silver', 'silver'),
    )
    service_choice = (
        ('internate','enternate'),
        ('data','data')
    )
    mode_choice = (
        ('microwave','wicrowave'),
        ('point_to_point','point_to_point'),
        ('fiber','fiber')
    )
    first_name = models.CharField(max_length=150)
    middle_name = models.CharField(max_length=150)    
    last_name = models.CharField(max_length=150)
    national_Id = models.CharField(max_length=50, unique=True)
    customer_type = models.CharField(max_length=50, choices=BUSINEES_TYPE_CHOICES)
    customer_level = models.CharField(max_length=50, choices=RESIDENTIAL_PACHAGE_CHOICES, null=True, blank=True)
    registered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customers")
    service_type = models.CharField(max_length=50, choices=service_choice)
    mode_of_transmision = models.CharField(max_length=50, choices=mode_choice)
    address = models.ForeignKey(Address, on_delete=models.CASCADE, related_name="customers")
    bts = models.ForeignKey(Bts, on_delete=models.SET_NULL, null=True, blank=True, related_name="customers")

    def __str__(self):
        return f"{self.first_name} {self.middle_name} {self.last_name} ({self.national_Id})"


class NetworkRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('declined', 'Declined'),
        ('paid', 'Paid'),
    )

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    salesman = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='salesman_requests')
    technical = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='tech_approvals')
    bandwidth_plan = models.ForeignKey(BandWidthPlan, on_delete=models.SET_NULL, null=True, blank=True)  
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    remarks = models.CharField(max_length=255, blank=True)  
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Request for {self.customer} ({self.status})"

