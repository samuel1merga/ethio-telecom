from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, HttpResponseForbidden
from django.http import JsonResponse
from .models import User, Customer, NetworkRequest, BandWidthPlan
from .forms import (
    CustomLoginForm,
    SalesmanCreationForm,
    TechnicalCreationForm,
    AddressForm,
    Address,
)

# ----------------------------
# Setup Hardcoded Admin User
# ----------------------------
def setup_admin_user(request):
    username = "admin"
    password = "admin123"
    email = "admin@example.com"

    if User.objects.filter(username=username).exists():
        return HttpResponse("Admin user already exists.")

    admin_user = User.objects.create_user(
        username=username,
        email=email,
        password=password
    )
    admin_user.role = 'admin'
    admin_user.save()

    return HttpResponse("Admin user created successfully.")


# ----------------------------
# Custom Decorators
# ----------------------------
def admin_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role == 'admin':
            return view_func(request, *args, **kwargs)
        return HttpResponseForbidden("Admins only.")
    return _wrapped_view

def role_required(allowed_roles=[]):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated and request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden("You do not have permission to access this page.")
        return _wrapped_view
    return decorator

# ----------------------------
# Home Page
# ----------------------------
def home(request):
    return render(request, 'home.html', {'user': request.user})


# ----------------------------
# Login & Logout
# ----------------------------
def login(request):
    if request.method == 'POST':
        form = CustomLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                auth_login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")

                if user.role == 'admin':
                    return redirect('custom_admin_dashboard')
                elif user.role == 'salesman':
                    return redirect('salesman_dashboard')
                elif user.role == 'technical':
                    return redirect('review_requests')
                else:
                    return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = CustomLoginForm()

    return render(request, 'login.html', {'form': form})


def logout(request):
    auth_logout(request)
    return redirect('home')


# ----------------------------
# Admin Dashboard & User Creation
# ----------------------------
@login_required
@admin_required
def custom_admin_dashboard(request):
    users = User.objects.all()
    user_count = User.objects.count()
    customer_count = Customer.objects.count()
    request_count = NetworkRequest.objects.count()

    return render(request, 'admin/dashboard.html', {
        'user_count': user_count,
        'customer_count': customer_count,
        'request_count': request_count,
        'users': users,
    })


@login_required
@admin_required
def create_salesman(request):
    if request.method == 'POST':
        form = SalesmanCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Salesman user created.")
            return redirect('custom_admin_dashboard')
    else:
        form = SalesmanCreationForm()

    return render(request, 'admin/create_salesman.html', {'form': form})


@login_required
@admin_required
def create_technical(request):
    if request.method == 'POST':
        form = TechnicalCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Technical team user created.")
            return redirect('custom_admin_dashboard')
    else:
        form = TechnicalCreationForm()

    return render(request, 'admin/create_technical.html', {'form': form})

@login_required
@admin_required
def create_bandwidth_plan(request):
    if request.method == "POST":
        name = request.POST.get('name').strip()
        speed = request.POST.get('speed')
        price = request.POST.get('price')
        customer_type = request.POST.get('customer_type')  

        if not name or not speed or not price or not customer_type:
            messages.error(request, "All fields are required.")
            return render(request, 'admin/create_bandWidthPlan.html')

        try:
            speed = int(speed)
            price = float(price)
            if speed <= 0 or price < 0:
                raise ValueError
        except ValueError:
            messages.error(request, "Please enter valid numeric values for speed and price.")
            return render(request, 'admin/create_bandWidthPlan.html')

        BandWidthPlan.objects.create(
            name=name,
            speed=speed,
            price=price,
            customer_type=customer_type
        )
        messages.success(request, f"Bandwidth Plan '{name}' created successfully.")
        return redirect('create_bandwidth_plan')

    return render(request, 'admin/create_bandWidthPlan.html')

# ----------------------------
# Salesman Views
# ----------------------------

@login_required
@role_required(allowed_roles=['salesman'])
def salesman_dashboard(request):
    requests = NetworkRequest.objects.filter(salesman=request.user).exclude(status='paid')

    context = {
        'requests': requests,
    }
    return render(request, 'salesman/dashboard.html', context)

@login_required
@role_required(allowed_roles=['salesman'])
def customers(request):
    customer = NetworkRequest.objects.filter(status='paid')

    context = {
        'customers':customer,
    }
    return render(request,'salesman/customer.html', context)




@login_required
@role_required(allowed_roles=['salesman'])
def register_customer(request):

    plans = BandWidthPlan.objects.all()  

    if request.method == "POST":
        first_name = request.POST.get('first_name')
        middle_name = request.POST.get('middle_name')
        last_name = request.POST.get('last_name')
        national_id = request.POST.get('national_Id')
        customer_type = request.POST.get('customer_type')
        customer_level = request.POST.get('customer_level', '')
        service_type = request.POST.get('service_type')
        mode_of_transmision = request.POST.get('mode_of_transmision')
        region = request.POST.get('region', '').strip()
        city = request.POST.get('city', '').strip()
        zone = request.POST.get('zone', '').strip()
        wereda = request.POST.get('wereda', '').strip()
        kebele = request.POST.get('kebele', '').strip()

        if not all([first_name, last_name, national_id, customer_type, mode_of_transmision, service_type]):
            messages.error(request, "Please fill all required customer fields.")
            return render(request, 'salesman/register_customer.html', {'post': request.POST, 'plans': plans})

    
        address, _ = Address.objects.get_or_create(region=region, city=city, zone=zone, wereda=wereda, kebele=kebele)
        bts = getattr(address, 'bts', None)
        if not bts:
            messages.error(request, "No BTS assigned to this address.")
            return render(request, 'salesman/register_customer.html', {'post': request.POST, 'plans': plans})

        if bts.remaining_capacity is None:
            bts.remaining_capacity = bts.total_capacity
            bts.save()

        customer = Customer.objects.create(
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            national_Id=national_id,
            customer_type=customer_type,
            customer_level=customer_level,
            registered_by=request.user,
            address=address,
            mode_of_transmision=mode_of_transmision,
            service_type=service_type,
            bts=bts
        )

        plan_id = request.POST.get('bandwidth_plan')
        if not plan_id:
            messages.error(request, "Please select a bandwidth plan.")
            customer.delete()
            return render(request, 'salesman/register_customer.html', {'post': request.POST, 'plans': plans})

        try:
            plan = BandWidthPlan.objects.get(pk=plan_id)
        except BandWidthPlan.DoesNotExist:
            messages.error(request, "Selected bandwidth plan does not exist.")
            customer.delete()
            return render(request, 'salesman/register_customer.html', {'post': request.POST, 'plans': plans})

        if bts.remaining_capacity >= plan.speed:
            bts.remaining_capacity -= plan.speed
            bts.save()

            NetworkRequest.objects.create(
                customer=customer,
                salesman=request.user,
                bandwidth_plan=plan,
                status='pending'
            )

            messages.success(request, f"Customer registered with {plan.name}. Remaining BTS capacity: {bts.remaining_capacity} Mbps")
        else:
            messages.error(request, f"Not enough remaining capacity on this BTS ({bts.remaining_capacity} Mbps left).")
            customer.delete()
            return render(request, 'salesman/register_customer.html', {'post': request.POST, 'plans': plans})

        return redirect('salesman_dashboard')

    return render(request, 'salesman/register_customer.html', {'plans': plans, 'post': {}, 'address_data': {}})



@login_required
def get_bts_code(request):
    region = request.GET.get('region', '').strip()
    city = request.GET.get('city', '').strip()
    zone = request.GET.get('zone', '').strip()
    wereda = request.GET.get('wereda', '').strip()
    kebele = request.GET.get('kebele', '').strip()

    bts_code = None
    remaining_capacity = None

    address_qs = Address.objects.filter(
        region=region, city=city, zone=zone, wereda=wereda, kebele=kebele
    )

    if address_qs.exists():
        address = address_qs.first()
        if hasattr(address, 'bts'):
            bts = address.bts
            bts_code = bts.bts_code

            total_requests = NetworkRequest.objects.filter(customer__bts=bts).count()

            if total_requests == 0:
                remaining_capacity = bts.total_capacity
            else:
                remaining_capacity = bts.remaining_capacity

    return JsonResponse({
        'bts_code': bts_code,
        'remaining_capacity': remaining_capacity
    })
    
@login_required
@role_required(allowed_roles=['salesman'])
def payment_confirmation(request, request_id):
    net_request = get_object_or_404(NetworkRequest, id=request_id, salesman=request.user)
    
    if net_request.status != 'approved':
        return HttpResponseForbidden("Only approved requests can be paid.")

    if request.method == 'POST':
        net_request.status = 'paid'
        net_request.save()
        messages.success(
            request, 
            f"Payment confirmed for {net_request.customer.first_name} {net_request.customer.last_name}."
        )
        return redirect('salesman_dashboard')

    return render(request, 'salesman/payment_confirmation.html', {
        'request_obj': net_request
    })

# ----------------------------
# Technical Team Views
# ----------------------------
@login_required
@role_required(allowed_roles=['technical'])
def review_requests(request):
    pending = NetworkRequest.objects.filter(status='pending')
    return render(request, 'technical_team/review_requests.html', {'requests': pending})

@login_required
@role_required(allowed_roles=['technical'])
def add_address_bts(request):
    if request.method == "POST":
        form = AddressForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("review_requests")  
    else:
        form = AddressForm()
    return render(request, "technical_team/add_address_bts.html", {"form": form})




@login_required
@role_required(allowed_roles=['technical'])
def approve_request(request, request_id):
    net_request = get_object_or_404(NetworkRequest, id=request_id)
    
    if net_request.status == 'pending':
        net_request.status = 'approved'
        net_request.technical = request.user 
        net_request.save()
        messages.success(
            request, 
            f"Request for {net_request.customer.first_name} {net_request.customer.last_name} approved."
        )
    
    return redirect('review_requests')


@login_required
@role_required(allowed_roles=['technical'])
def decline_request(request, request_id):
    net_request = get_object_or_404(NetworkRequest, id=request_id)
    
    if net_request.status == 'pending':
        net_request.status = 'declined'
        net_request.technical = request.user  
        net_request.save()
        messages.success(
            request, 
            f"Request for {net_request.customer.first_name} {net_request.customer.last_name} declined."
        )
    
    return redirect('review_requests')