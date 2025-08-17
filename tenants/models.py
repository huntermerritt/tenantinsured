"""
Tenant Models

This module defines the Tenant model which represents prospective or current
tenants that property managers are tracking for insurance purposes.
"""

from django.db import models
from django.contrib.auth.models import User
import uuid


class Tenant(models.Model):
    """
    Represents a tenant (prospective or current) being managed by a property owner.
    
    The Tenant model stores basic contact and identification information for individuals
    who need to provide insurance documentation as part of the rental process.
    Each tenant is associated with a User (the property manager/owner) who created their record.
    
    Attributes:
        id (UUIDField): Primary key using UUID for security and uniqueness
        first_name (CharField): Tenant's first name (max 100 characters)
        last_name (CharField): Tenant's last name (max 100 characters) 
        email (EmailField): Tenant's email address for communication
        phone (CharField): Optional phone number (max 20 characters)
        current_address (TextField): Current address of the tenant
        created_by (ForeignKey): The User (property manager) who created this tenant record
        created_at (DateTimeField): Timestamp when record was created (auto-set)
        updated_at (DateTimeField): Timestamp when record was last modified (auto-updated)
    """
    
    # Use UUID as primary key for better security and to avoid enumeration attacks
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic tenant information
    first_name = models.CharField(max_length=100, help_text="Tenant's first name")
    last_name = models.CharField(max_length=100, help_text="Tenant's last name")
    email = models.EmailField(help_text="Primary email address for communication")
    phone = models.CharField(max_length=20, blank=True, help_text="Optional phone number")
    current_address = models.TextField(help_text="Current residential address")
    
    # Relationship to the property manager/owner who manages this tenant
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        help_text="The property manager/owner who created this tenant record"
    )
    
    # Timestamp fields for tracking record lifecycle
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return string representation showing tenant's full name."""
        return f"{self.first_name} {self.last_name}"

    class Meta:
        """Model metadata configuration."""
        # Order tenants by most recently created first
        ordering = ['-created_at']
        verbose_name = "Tenant"
        verbose_name_plural = "Tenants"