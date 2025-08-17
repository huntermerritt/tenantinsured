"""
Insurance Models

This module defines models for managing insurance documents and verification workflow.
The main model is InsuranceDocument which handles the entire lifecycle from request
creation to document upload, verification, and management.
"""

from django.db import models
from django.contrib.auth.models import User
from tenants.models import Tenant
import uuid
import os


def insurance_upload_path(instance, filename):
    """
    Generate upload path for insurance documents.
    
    Organizes files by tenant ID to keep documents separated and secure.
    
    Args:
        instance: The InsuranceDocument instance
        filename: Original filename of the uploaded file
        
    Returns:
        str: Path in format 'insurance/{tenant_id}/{filename}'
    """
    return f'insurance/{instance.tenant.id}/{filename}'


class InsuranceDocument(models.Model):
    """
    Represents an insurance document in the system's workflow.
    
    This model handles the complete insurance management process:
    1. Property managers create requests (status='pending')
    2. Tenants upload documents via one-time links (status='uploaded') 
    3. Employees verify documents (status='verified' or 'rejected')
    4. System tracks expiration and renewal needs
    
    The model supports multiple document types (PDF, JPG, PNG) and includes
    comprehensive verification tracking with notes and timestamps.
    """
    
    # Supported document file types
    DOCUMENT_TYPES = [
        ('pdf', 'PDF'),
        ('jpeg', 'JPEG'),
        ('jpg', 'JPG'),
        ('png', 'PNG'),
    ]

    # Document lifecycle status options
    STATUS_CHOICES = [
        ('pending', 'Pending Upload'),      # Request created, waiting for tenant upload
        ('uploaded', 'Uploaded'),           # Document uploaded, needs verification
        ('verified', 'Verified'),           # Document verified and approved
        ('expired', 'Expired'),             # Document past expiration date
        ('rejected', 'Rejected'),           # Document rejected during verification
    ]

    # Primary key and relationships
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant, 
        on_delete=models.CASCADE, 
        related_name='insurance_documents',
        help_text="The tenant this insurance document belongs to"
    )
    
    # Insurance policy details
    policy_number = models.CharField(
        max_length=100,
        help_text="Insurance policy number"
    )
    insurance_company = models.CharField(
        max_length=200,
        help_text="Name of the insurance company"
    )
    policy_type = models.CharField(
        max_length=100, 
        help_text="e.g., Renters Insurance, Liability Insurance"
    )
    coverage_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        help_text="Coverage amount in dollars"
    )
    
    # Policy date range
    effective_date = models.DateField(help_text="When the policy becomes effective")
    expiration_date = models.DateField(help_text="When the policy expires")
    
    # Document file and metadata
    document_file = models.FileField(
        upload_to=insurance_upload_path, 
        blank=True, 
        null=True,
        help_text="The uploaded insurance document file"
    )
    document_type = models.CharField(
        max_length=10, 
        choices=DOCUMENT_TYPES, 
        blank=True,
        help_text="File type (auto-detected on upload)"
    )
    
    # Workflow status and security
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        help_text="Current status in the workflow"
    )
    upload_token = models.UUIDField(
        default=uuid.uuid4, 
        unique=True, 
        help_text="One-time upload token for secure document submission"
    )
    
    # Upload tracking
    uploaded_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        help_text="User who uploaded the document (if uploaded via admin)"
    )
    
    # Verification tracking
    verified_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='verified_documents',
        help_text="Employee who verified this document"
    )
    verified_at = models.DateTimeField(
        null=True, 
        blank=True,
        help_text="When the document was verified"
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="Whether the document has been verified and approved"
    )
    verification_notes = models.TextField(
        blank=True, 
        help_text="Notes from verification process"
    )
    
    # Timestamp tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Additional notes
    notes = models.TextField(
        blank=True,
        help_text="General notes about this insurance document"
    )

    def __str__(self):
        """Return string representation with tenant, company, and policy number."""
        return f"{self.tenant} - {self.insurance_company} ({self.policy_number})"

    @property
    def is_expired(self):
        """
        Check if the insurance policy has expired.
        
        Returns:
            bool: True if the expiration date is in the past
        """
        from django.utils import timezone
        return self.expiration_date < timezone.now().date()

    @property
    def expires_soon(self):
        """
        Check if the insurance policy expires within 30 days.
        
        Returns:
            bool: True if the policy expires within 30 days
        """
        from django.utils import timezone
        from datetime import timedelta
        return self.expiration_date <= (timezone.now().date() + timedelta(days=30))

    def save(self, *args, **kwargs):
        """
        Override save to automatically detect document type and update status.
        
        When a document file is uploaded, this method:
        1. Auto-detects the file type from the extension
        2. Updates status from 'pending' to 'uploaded' if a file is attached
        """
        if self.document_file:
            # Auto-detect document type from file extension
            self.document_type = os.path.splitext(self.document_file.name)[1][1:].lower()
            
            # Automatically change status from pending to uploaded when file is attached
            if self.status == 'pending':
                self.status = 'uploaded'
                
        super().save(*args, **kwargs)

    class Meta:
        """Model metadata configuration."""
        # Order by most recently created first
        ordering = ['-created_at']
        verbose_name = "Insurance Document"
        verbose_name_plural = "Insurance Documents"