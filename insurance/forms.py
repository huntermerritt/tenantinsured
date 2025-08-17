from django import forms
from .models import InsuranceDocument


class InsuranceUploadForm(forms.ModelForm):
    class Meta:
        model = InsuranceDocument
        fields = [
            'policy_number', 'insurance_company', 'policy_type', 
            'coverage_amount', 'effective_date', 'expiration_date', 
            'document_file', 'notes'
        ]
        widgets = {
            'policy_number': forms.TextInput(attrs={'class': 'form-control'}),
            'insurance_company': forms.TextInput(attrs={'class': 'form-control'}),
            'policy_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Renters Insurance'}),
            'coverage_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'effective_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expiration_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'document_file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class InsuranceRequestForm(forms.ModelForm):
    """Form for landlords to create insurance upload requests"""
    class Meta:
        model = InsuranceDocument
        fields = [
            'policy_type', 'coverage_amount', 'effective_date', 
            'expiration_date', 'notes'
        ]
        widgets = {
            'policy_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Renters Insurance'}),
            'coverage_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'effective_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expiration_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Special instructions for the tenant...'}),
        }


class InsuranceVerificationForm(forms.ModelForm):
    """Form for editing insurance details during verification"""
    class Meta:
        model = InsuranceDocument
        fields = [
            'policy_number', 'insurance_company', 'policy_type', 
            'coverage_amount', 'effective_date', 'expiration_date'
        ]
        widgets = {
            'policy_number': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'insurance_company': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'policy_type': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'placeholder': 'e.g., Renters Insurance'
            }),
            'coverage_amount': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'step': '0.01'
            }),
            'effective_date': forms.DateInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'type': 'date'
            }),
            'expiration_date': forms.DateInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'type': 'date'
            }),
        }