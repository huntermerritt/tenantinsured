from django.contrib import admin
from .models import InsuranceDocument


@admin.register(InsuranceDocument)
class InsuranceDocumentAdmin(admin.ModelAdmin):
    list_display = ('tenant', 'insurance_company', 'policy_number', 'status', 'is_verified', 'verified_by', 'expiration_date', 'created_at')
    list_filter = ('status', 'is_verified', 'document_type', 'expiration_date', 'created_at', 'verified_by')
    search_fields = ('tenant__first_name', 'tenant__last_name', 'insurance_company', 'policy_number')
    readonly_fields = ('id', 'upload_token', 'created_at', 'updated_at', 'is_expired', 'expires_soon')
    
    fieldsets = (
        ('Tenant Information', {
            'fields': ('tenant',)
        }),
        ('Insurance Details', {
            'fields': ('policy_number', 'insurance_company', 'policy_type', 'coverage_amount')
        }),
        ('Policy Dates', {
            'fields': ('effective_date', 'expiration_date')
        }),
        ('Document', {
            'fields': ('document_file', 'document_type', 'status')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_by', 'verified_at', 'verification_notes'),
            'classes': ('collapse',)
        }),
        ('Additional Information', {
            'fields': ('notes', 'uploaded_by'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('id', 'upload_token', 'created_at', 'updated_at', 'is_expired', 'expires_soon'),
            'classes': ('collapse',)
        })
    )
    
    def get_readonly_fields(self, request, obj=None):
        readonly = list(self.readonly_fields)
        if obj:
            readonly.append('document_type')
            # Make verification fields read-only if already verified
            if obj.is_verified:
                readonly.extend(['verified_by', 'verified_at'])
        return readonly
    
    def save_model(self, request, obj, form, change):
        # Auto-set verified_by and verified_at when is_verified is checked
        if obj.is_verified and not obj.verified_by:
            obj.verified_by = request.user
            from django.utils import timezone
            obj.verified_at = timezone.now()
            if obj.status in ['pending', 'uploaded']:
                obj.status = 'verified'
        super().save_model(request, obj, form, change)
