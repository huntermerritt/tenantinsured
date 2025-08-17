from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, Http404
from django.core.paginator import Paginator
from django.db.models import Q
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
import os
from .models import InsuranceDocument
from .forms import InsuranceUploadForm, InsuranceRequestForm, InsuranceVerificationForm
from tenants.models import Tenant


@login_required
def insurance_list(request):
    search_query = request.GET.get('search', '')
    documents = InsuranceDocument.objects.filter(
        tenant__created_by=request.user
    ).select_related('tenant')
    
    if search_query:
        documents = documents.filter(
            Q(tenant__first_name__icontains=search_query) |
            Q(tenant__last_name__icontains=search_query) |
            Q(insurance_company__icontains=search_query) |
            Q(policy_number__icontains=search_query)
        )
    
    paginator = Paginator(documents, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
    }
    return render(request, 'insurance/insurance_list.html', context)


def upload_insurance(request, token):
    """Public view for tenants to upload insurance documents using one-time token"""
    try:
        insurance_doc = get_object_or_404(InsuranceDocument, upload_token=token, status='pending')
    except:
        messages.error(request, 'Invalid or expired upload link.')
        return render(request, 'insurance/upload_error.html')
    
    if request.method == 'POST':
        form = InsuranceUploadForm(request.POST, request.FILES, instance=insurance_doc)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.status = 'uploaded'
            doc.save()
            
            messages.success(request, 'Insurance document uploaded successfully!')
            return render(request, 'insurance/upload_success.html', {'document': doc})
    else:
        form = InsuranceUploadForm(instance=insurance_doc)
    
    context = {
        'form': form,
        'insurance_doc': insurance_doc,
        'tenant': insurance_doc.tenant,
    }
    return render(request, 'insurance/upload_insurance.html', context)


@login_required
def view_insurance_document(request, doc_id):
    document = get_object_or_404(
        InsuranceDocument, 
        id=doc_id, 
        tenant__created_by=request.user
    )
    
    if document.document_file:
        try:
            file_path = document.document_file.path
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    response = HttpResponse(f.read())
                    
                # Set appropriate content type
                if document.document_type == 'pdf':
                    response['Content-Type'] = 'application/pdf'
                elif document.document_type in ['jpg', 'jpeg']:
                    response['Content-Type'] = 'image/jpeg'
                elif document.document_type == 'png':
                    response['Content-Type'] = 'image/png'
                else:
                    response['Content-Type'] = 'application/octet-stream'
                
                response['Content-Disposition'] = f'inline; filename="{os.path.basename(file_path)}"'
                return response
        except:
            pass
    
    raise Http404("Document not found")


@login_required
def expiring_policies(request):
    thirty_days_from_now = timezone.now().date() + timedelta(days=30)
    documents = InsuranceDocument.objects.filter(
        tenant__created_by=request.user,
        expiration_date__lte=thirty_days_from_now,
        expiration_date__gte=timezone.now().date()
    ).select_related('tenant').order_by('expiration_date')
    
    context = {
        'documents': documents,
    }
    return render(request, 'insurance/expiring_policies.html', context)


@login_required
def create_insurance_request(request, tenant_id):
    """Create a new insurance upload request for a tenant"""
    tenant = get_object_or_404(Tenant, id=tenant_id, created_by=request.user)
    
    if request.method == 'POST':
        form = InsuranceRequestForm(request.POST)
        if form.is_valid():
            insurance_doc = form.save(commit=False)
            insurance_doc.tenant = tenant
            insurance_doc.save()
            
            # Generate upload URL
            upload_url = request.build_absolute_uri(
                f'/insurance/upload/{insurance_doc.upload_token}/'
            )
            
            messages.success(
                request, 
                f'Insurance request created! Send this link to {tenant.first_name}: {upload_url}'
            )
            return redirect('tenant_detail', tenant_id=tenant.id)
    else:
        form = InsuranceRequestForm()
    
    context = {
        'form': form,
        'tenant': tenant,
    }
    return render(request, 'insurance/create_request.html', context)


@login_required
def verify_insurance(request, doc_id):
    """Verify an insurance document"""
    document = get_object_or_404(
        InsuranceDocument, 
        id=doc_id, 
        tenant__created_by=request.user
    )
    
    if request.method == 'POST':
        verification_notes = request.POST.get('verification_notes', '')
        verify_action = request.POST.get('verify_action')
        
        # Handle document editing
        if 'update_document' in request.POST:
            form = InsuranceVerificationForm(request.POST, instance=document)
            if form.is_valid():
                form.save()
                messages.success(request, 'Document information updated successfully!')
                return redirect('verify_insurance', doc_id=document.id)
        
        # Handle verification actions
        elif verify_action == 'verify':
            # First update the document with any form changes
            form = InsuranceVerificationForm(request.POST, instance=document)
            if form.is_valid():
                document = form.save(commit=False)
            
            document.is_verified = True
            document.status = 'verified'
            document.verified_by = request.user
            document.verified_at = timezone.now()
            document.verification_notes = verification_notes
            document.save()
            messages.success(request, 'Insurance document has been verified successfully!')
            return redirect('insurance_list')
            
        elif verify_action == 'reject':
            document.status = 'rejected'
            document.verification_notes = verification_notes
            document.save()
            messages.warning(request, 'Insurance document has been rejected.')
            return redirect('insurance_list')
    
    form = InsuranceVerificationForm(instance=document)
    context = {
        'document': document,
        'form': form,
    }
    return render(request, 'insurance/verify_insurance.html', context)


@login_required
def unverified_insurance(request):
    """List all unverified insurance documents"""
    documents = InsuranceDocument.objects.filter(
        tenant__created_by=request.user,
        status='uploaded',
        is_verified=False
    ).select_related('tenant').order_by('-created_at')
    
    context = {
        'documents': documents,
    }
    return render(request, 'insurance/unverified_insurance.html', context)


@login_required
def delete_insurance_document(request, doc_id):
    """Delete an insurance document"""
    document = get_object_or_404(
        InsuranceDocument, 
        id=doc_id, 
        tenant__created_by=request.user
    )
    
    if request.method == 'POST':
        tenant_id = document.tenant.id
        document_name = f"{document.insurance_company} - {document.policy_number}" if document.insurance_company and document.policy_number else "Insurance document"
        
        # Delete the file if it exists
        if document.document_file:
            try:
                document.document_file.delete()
            except:
                pass
        
        document.delete()
        messages.success(request, f'{document_name} has been deleted successfully.')
        return redirect('tenant_detail', tenant_id=tenant_id)
    
    return redirect('verify_insurance', doc_id=doc_id)


@login_required
def delete_insurance_request(request, doc_id):
    """Delete a pending insurance request"""
    document = get_object_or_404(
        InsuranceDocument, 
        id=doc_id, 
        tenant__created_by=request.user,
        status='pending'  # Only allow deletion of pending requests
    )
    
    if request.method == 'POST':
        tenant_id = document.tenant.id
        document.delete()
        messages.success(request, 'Insurance request has been deleted successfully.')
        return redirect('tenant_detail', tenant_id=tenant_id)
    
    return redirect('tenant_detail', tenant_id=document.tenant.id)
