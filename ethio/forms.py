from django import forms
from .models import BandWidthPlan, NetworkRequest, User, Address, Bts


# -----------------------------
# Address + BTS Form (Technical Team)
# -----------------------------
class AddressForm(forms.ModelForm):
    bts_code = forms.CharField(label="BTS Code", max_length=20)
    total_capacity = forms.IntegerField(label="Total Capacity (Mbps)")

    class Meta:
        model = Address
        fields = ['region', 'city', 'zone', 'wereda', 'kebele']

    def save(self, commit=True):
        address = super().save(commit=commit)
        # Create BTS with total_capacity; remaining_capacity is auto-set
        Bts.objects.create(
            address=address,
            bts_code=self.cleaned_data['bts_code'],
            total_capacity=self.cleaned_data['total_capacity']
        )
        return address


# -----------------------------
# Network Request Form (Salesman)
# -----------------------------
class NetworkRequestForm(forms.ModelForm):
    bandwidth_plan = forms.ModelChoiceField(
        queryset=BandWidthPlan.objects.none(),  # Initially empty
        label="Select Bandwidth Plan",
        required=True,
        empty_label="-- Select Plan --"
    )

    class Meta:
        model = NetworkRequest
        fields = ['bandwidth_plan']

    def __init__(self, *args, **kwargs):
        customer_type = kwargs.pop('customer_type', None)
        super().__init__(*args, **kwargs)
        if customer_type:
            self.fields['bandwidth_plan'].queryset = BandWidthPlan.objects.filter(customer_type=customer_type)


# -----------------------------
# Custom Login Form
# -----------------------------
class CustomLoginForm(forms.Form):
    username = forms.CharField(max_length=150, label='Username')
    password = forms.CharField(widget=forms.PasswordInput, label='Password')


# -----------------------------
# Salesman Creation Form
# -----------------------------
class SalesmanCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = None

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        user.role = 'salesman'
        if commit:
            user.save()
        return user


# -----------------------------
# Technical User Creation Form
# -----------------------------
class TechnicalCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = None

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        user.role = 'technical'
        if commit:
            user.save()
        return user
