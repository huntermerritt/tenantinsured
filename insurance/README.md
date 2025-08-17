# Insurance App

The insurance app manages the complete insurance document workflow from request creation to verification and approval.

## Overview

This Django app provides:
- **Document Management**: Complete insurance document lifecycle
- **Secure Upload**: One-time token-based tenant uploads
- **Verification Workflow**: Employee review and approval process
- **File Security**: Authenticated access to all documents

## Models

### InsuranceDocument
Core model handling the insurance document workflow.

**Workflow States:**
1. `pending` - Request created, waiting for tenant upload
2. `uploaded` - Document uploaded, needs verification
3. `verified` - Document verified and approved
4. `expired` - Document past expiration date
5. `rejected` - Document rejected during verification

**Key Fields:**
- `id` (UUIDField): Primary key for security
- `tenant` (ForeignKey): Associated tenant
- `policy_number` (CharField): Insurance policy number
- `insurance_company` (CharField): Insurance provider name
- `policy_type` (CharField): Type of insurance (e.g., Renters)
- `coverage_amount` (DecimalField): Coverage amount in dollars
- `effective_date` (DateField): Policy start date
- `expiration_date` (DateField): Policy end date
- `document_file` (FileField): Uploaded document (PDF/JPG/PNG)
- `status` (CharField): Current workflow status
- `upload_token` (UUIDField): One-time upload security token

**Verification Fields:**
- `verified_by` (ForeignKey): Employee who verified
- `verified_at` (DateTimeField): Verification timestamp
- `is_verified` (BooleanField): Verification status
- `verification_notes` (TextField): Verification notes

**Properties:**
- `is_expired`: Checks if policy has expired
- `expires_soon`: Checks if policy expires within 30 days

## Views

### Public Views
- `upload_insurance`: Public tenant upload using one-time tokens
- No authentication required, token-based security

### Management Views  
- `insurance_list`: List all insurance documents with search
- `create_insurance_request`: Create new insurance requests
- `expiring_policies`: Dashboard for policies expiring soon

### Verification Views
- `verify_insurance`: Side-by-side document viewer and verification form
- `unverified_insurance`: Queue of documents needing verification
- Allows editing document details during verification

### Document Access
- `view_insurance_document`: Secure document viewer with authentication
- Supports PDF iframe and image display
- Access control based on tenant ownership

### Delete Operations
- `delete_insurance_document`: Remove documents with file cleanup
- `delete_insurance_request`: Remove pending requests
- Confirmation workflows and proper cleanup

## Forms

### InsuranceUploadForm
Public form for tenant document uploads.
- All insurance details and file upload
- Bootstrap CSS styling for public interface
- File type validation (PDF, JPG, PNG)

### InsuranceRequestForm
Form for property managers to create requests.
- Basic insurance requirements
- Creates pending documents with upload tokens

### InsuranceVerificationForm
Form for editing documents during verification.
- Tailwind CSS styling for admin interface
- Editable policy details (numbers, dates, amounts)
- Integrated with verification workflow

## Admin Interface

### InsuranceDocumentAdmin
Comprehensive admin with organized fieldsets:

**Sections:**
- Tenant Information
- Insurance Details  
- Policy Dates
- Document Upload
- Verification Status
- Additional Information
- System Information (collapsed)

**Features:**
- List view with verification status
- Filtering by status, verification, dates
- Search by tenant name, company, policy number
- Auto-timestamps on verification
- Read-only fields for security

**Smart Behaviors:**
- Auto-sets verified_by and verified_at on approval
- Updates status when is_verified is checked
- Prevents editing of already-verified documents

## Templates

### Upload Templates
- `upload_insurance.html`: Public tenant upload form
- `upload_success.html`: Confirmation page after upload
- `upload_error.html`: Error handling for invalid tokens

### Management Templates
- `insurance_list.html`: Paginated list with search and filtering
- `create_request.html`: Form to create new insurance requests
- `expiring_policies.html`: Dashboard for upcoming expirations

### Verification Templates
- `verify_insurance.html`: Split-screen verification interface
  - Left: Document viewer (PDF iframe or image)
  - Right: Editable form with verification controls
- `unverified_insurance.html`: Queue with verification tips

**Verification Features:**
- Document viewer with full-screen option
- Editable insurance details form
- Separate "Update Information" button
- Verify/reject actions with notes
- Delete document option with confirmation

## URL Patterns

```python
urlpatterns = [
    path('', views.insurance_list, name='insurance_list'),
    path('upload/<uuid:token>/', views.upload_insurance, name='upload_insurance'),
    path('document/<uuid:doc_id>/', views.view_insurance_document, name='view_insurance_document'),
    path('verify/<uuid:doc_id>/', views.verify_insurance, name='verify_insurance'),
    path('unverified/', views.unverified_insurance, name='unverified_insurance'),
    path('expiring/', views.expiring_policies, name='expiring_policies'),
    path('request/<uuid:tenant_id>/', views.create_insurance_request, name='create_insurance_request'),
    path('delete/<uuid:doc_id>/', views.delete_insurance_document, name='delete_insurance_document'),
    path('delete-request/<uuid:doc_id>/', views.delete_insurance_request, name='delete_insurance_request'),
]
```

## Security Features

### File Access Control
- No direct media URL access - removed from main urls.py
- All files accessed through authenticated views
- Tenant ownership verification required
- One-time upload tokens for public access

### Upload Security
- File type validation (PDF, JPG, PNG only)
- Unique upload tokens prevent unauthorized access
- Token-based uploads don't require tenant accounts
- File organization by tenant ID

### Data Protection
- UUID primary keys prevent enumeration
- User isolation - only see own tenants' documents
- CSRF protection on all forms
- Secure file handling and cleanup

## File Management

### Upload Path Function
```python
def insurance_upload_path(instance, filename):
    return f'insurance/{instance.tenant.id}/{filename}'
```

### Features
- Organized by tenant ID for separation
- Supports multiple documents per tenant
- Auto-detection of file types on upload
- Proper file cleanup on deletion

## Workflow Integration

### Status Transitions
1. **Request Creation**: Property manager creates pending document
2. **Token Generation**: System generates one-time upload token
3. **Tenant Upload**: Tenant uploads via secure link (pending → uploaded)
4. **Verification**: Employee reviews and approves (uploaded → verified/rejected)
5. **Expiration Tracking**: System monitors for upcoming expirations

### Employee Workflow
- Dashboard shows unverified documents
- Side-by-side verification interface
- Edit capabilities for incorrect information
- Comprehensive notes and audit trail
- Delete options with proper confirmations

## Integration Points

### With Tenants App
- Foreign key relationship to Tenant model
- Displayed in tenant detail views
- Counted in dashboard statistics
- Included in tenant deletion cascade

### With User Management
- Verification tracking by employee
- Access control based on tenant ownership
- Admin permissions for advanced features

## Development Notes

### Performance Considerations
- select_related used for tenant queries
- Optimized file serving through views
- Pagination for large document lists
- Efficient status filtering

### Error Handling
- Graceful handling of missing files
- Token validation and expiration
- User-friendly error messages
- Proper HTTP status codes

### Future Enhancements
- Email notifications for expiring policies
- Batch verification operations
- Document versioning system
- Integration with insurance APIs
- Automated expiration tracking