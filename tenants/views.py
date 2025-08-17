"""
Tenant Views

This module contains views for tenant management, dashboard functionality,
and core navigation for property managers in the TenantTools system.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from datetime import timedelta
from django.utils import timezone
from .models import Tenant
from .forms import TenantForm
from insurance.models import InsuranceDocument


@login_required
def dashboard(request):
    """
    Main dashboard view displaying key metrics and recent activity.
    
    Provides property managers with an overview of:
    - Tenants added this month
    - Recent tenant activity
    - Insurance policies expiring within 30 days
    - Documents needing verification
    
    All data is filtered to show only the current user's tenants for security.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered dashboard template with context data
    """
    # Calculate start of current month for tenant count
    this_month = timezone.now().replace(day=1)
    tenants_this_month = Tenant.objects.filter(
        created_by=request.user,
        created_at__gte=this_month
    ).count()
    
    # Get recent tenants (up to 10) for quick access
    recent_tenants = Tenant.objects.filter(
        created_by=request.user
    ).select_related()[:10]
    
    # Find insurance policies expiring within 30 days
    thirty_days_from_now = timezone.now().date() + timedelta(days=30)
    expiring_insurance = InsuranceDocument.objects.filter(
        tenant__created_by=request.user,
        expiration_date__lte=thirty_days_from_now,
        expiration_date__gte=timezone.now().date()
    ).select_related('tenant')[:5]
    
    # Get unverified insurance documents that need attention
    unverified_insurance = InsuranceDocument.objects.filter(
        tenant__created_by=request.user,
        status='uploaded',
        is_verified=False
    ).select_related('tenant')[:5]
    
    context = {
        'recent_tenants': recent_tenants,
        'tenants_this_month': tenants_this_month,
        'expiring_insurance': expiring_insurance,
        'unverified_insurance': unverified_insurance,
    }
    return render(request, 'tenants/dashboard.html', context)


@login_required
def tenant_list(request):
    """
    Display paginated list of tenants with search functionality.
    
    Features:
    - Search by first name, last name, or email
    - Pagination (20 tenants per page)
    - User isolation (only current user's tenants)
    - Insurance status indicators
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered tenant list template with paginated results
    """
    search_query = request.GET.get('search', '')
    
    # Start with user's tenants only
    tenants = Tenant.objects.filter(created_by=request.user)
    
    # Apply search filter if provided
    if search_query:
        tenants = tenants.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    # Set up pagination
    paginator = Paginator(tenants, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
    }
    return render(request, 'tenants/tenant_list.html', context)


@login_required
def add_tenant(request):
    """
    Create a new tenant record.
    
    Handles both GET (display form) and POST (process form) requests.
    On successful creation, redirects to the tenant detail page.
    Associates the new tenant with the current user automatically.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered form template or redirect to tenant detail
    """
    if request.method == 'POST':
        form = TenantForm(request.POST)
        if form.is_valid():
            # Save form but don't commit to database yet
            tenant = form.save(commit=False)
            # Associate tenant with current user
            tenant.created_by = request.user
            tenant.save()
            
            messages.success(
                request, 
                f'Tenant {tenant.first_name} {tenant.last_name} added successfully!'
            )
            return redirect('tenant_detail', tenant_id=tenant.id)
    else:
        form = TenantForm()
    
    return render(request, 'tenants/add_tenant.html', {'form': form})


@login_required
def tenant_detail(request, tenant_id):
    """
    Display detailed view of a specific tenant and their insurance documents.
    
    Shows:
    - Complete tenant information
    - All associated insurance documents with status
    - Quick action buttons for common operations
    - Delete functionality with confirmation
    
    Security: Ensures user can only view their own tenants.
    
    Args:
        request: HTTP request object
        tenant_id: UUID of the tenant to display
        
    Returns:
        HttpResponse: Rendered tenant detail template
        
    Raises:
        Http404: If tenant not found or doesn't belong to current user
    """
    # Get tenant with ownership verification
    tenant = get_object_or_404(Tenant, id=tenant_id, created_by=request.user)
    
    # Get all insurance documents for this tenant
    insurance_documents = tenant.insurance_documents.all()
    
    # Check if there are any unverified documents for UI indicators
    has_unverified_documents = tenant.insurance_documents.filter(
        is_verified=False, 
        status='uploaded'
    ).exists()
    
    context = {
        'tenant': tenant,
        'insurance_documents': insurance_documents,
        'has_unverified_documents': has_unverified_documents,
    }
    return render(request, 'tenants/tenant_detail.html', context)


@login_required
def delete_tenant(request, tenant_id):
    """
    Delete a tenant and all associated insurance documents.
    
    This operation:
    1. Verifies tenant ownership by current user
    2. Deletes all associated insurance document files
    3. Removes the tenant record (cascades to documents)
    4. Provides user feedback
    5. Redirects to tenant list
    
    Security: Only POST requests are processed for safety.
    Files are cleaned up to prevent orphaned storage.
    
    Args:
        request: HTTP request object
        tenant_id: UUID of the tenant to delete
        
    Returns:
        HttpResponse: Redirect to tenant list or back to detail page
    """
    # Verify tenant ownership
    tenant = get_object_or_404(Tenant, id=tenant_id, created_by=request.user)
    
    if request.method == 'POST':
        tenant_name = f"{tenant.first_name} {tenant.last_name}"
        
        # Clean up all associated insurance document files
        for document in tenant.insurance_documents.all():
            if document.document_file:
                try:
                    document.document_file.delete()
                except Exception:
                    # Continue with deletion even if file cleanup fails
                    pass
        
        # Delete the tenant (documents will cascade automatically)
        tenant.delete()
        
        messages.success(
            request, 
            f'Tenant {tenant_name} and all associated documents have been deleted successfully.'
        )
        return redirect('tenant_list')
    
    # If not POST, redirect back to tenant detail
    return redirect('tenant_detail', tenant_id=tenant_id)