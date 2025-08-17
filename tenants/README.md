# Tenants App

The tenants app manages tenant information, dashboard functionality, and billing operations for the TenantTools system.

## Overview

This Django app provides:
- **Tenant Management**: CRUD operations for tenant records
- **Dashboard**: Main dashboard with statistics and overview
- **Billing Commands**: Management commands for Stripe invoice generation

## Models

### Tenant
Core model representing prospective or current tenants.

**Fields:**
- `id` (UUIDField): Primary key using UUID for security
- `first_name` (CharField): Tenant's first name
- `last_name` (CharField): Tenant's last name  
- `email` (EmailField): Primary email for communication
- `phone` (CharField): Optional phone number
- `current_address` (TextField): Current residential address
- `created_by` (ForeignKey): Property manager who created the record
- `created_at` (DateTimeField): Record creation timestamp
- `updated_at` (DateTimeField): Last modification timestamp

**Relationships:**
- One-to-many with `InsuranceDocument` via `insurance_documents` related name
- Many-to-one with `User` (property manager)

## Views

### Dashboard Views
- `dashboard`: Main dashboard with tenant stats, recent tenants, expiring insurance, and unverified documents
- Provides overview metrics and quick navigation

### Tenant CRUD Views
- `tenant_list`: Paginated list with search functionality
- `add_tenant`: Create new tenant records
- `tenant_detail`: View tenant information and associated insurance documents
- `delete_tenant`: Remove tenant and all associated documents (with confirmation)

### Key Features
- **Search**: Search tenants by name or email
- **Pagination**: Handle large tenant lists efficiently
- **Security**: User isolation - users only see their own tenants
- **Delete Safety**: Confirmation modals and cascade deletion of related documents

## Management Commands

### generate_billing
Comprehensive billing report generator for Stripe invoicing.

**Usage:**
```bash
python manage.py generate_billing [options]
```

**Options:**
- `--month YYYY-MM`: Specific month (default: current month)
- `--format {table,csv,json}`: Output format
- `--rate FLOAT`: Rate per tenant (default: $2.00)
- `--include-zero`: Include users with no tenants
- `--output-file FILE`: Save to file

**Features:**
- Counts active tenants per user for billing period
- Exports in multiple formats (table, CSV, JSON)
- Calculates total revenue and user statistics
- Historical billing for any month

### stripe_invoice_helper
Generates ready-to-use Stripe invoice creation instructions.

**Usage:**
```bash
python manage.py stripe_invoice_helper [options]
```

**Options:**
- `--month YYYY-MM`: Billing month
- `--rate FLOAT`: Rate per tenant
- `--min-charge FLOAT`: Minimum charge threshold

**Features:**
- Step-by-step Stripe dashboard instructions
- Pre-formatted invoice descriptions
- Stripe CLI commands for automation
- Customer email and billing information

## Forms

### TenantForm
ModelForm for creating and editing tenant records.

**Fields:**
- Basic contact information (name, email, phone)
- Current address
- Uses Tailwind CSS classes for styling

## Admin Interface

### TenantAdmin
Comprehensive admin interface with:
- List display showing key tenant information
- Search by name, email, phone
- Filtering by creation date and property manager
- Organized fieldsets for better UX
- Read-only system fields (ID, timestamps)

## Templates

### Dashboard Templates
- `dashboard.html`: Main dashboard with statistics cards and lists
- Shows tenant count, recent tenants, expiring policies, unverified documents

### Tenant Management Templates
- `tenant_list.html`: Paginated list with search and insurance status
- `add_tenant.html`: Form for creating new tenants
- `tenant_detail.html`: Comprehensive view with insurance documents and actions
- Includes delete confirmation modals and quick actions

### Key Template Features
- **Tailwind CSS**: Modern, responsive styling
- **Search Integration**: Real-time search with clear functionality
- **Status Indicators**: Visual insurance verification status
- **Action Buttons**: Quick access to common operations
- **Modal Confirmations**: Safe deletion workflows

## URL Patterns

```python
urlpatterns = [
    path('', views.dashboard, name='dashboard'),                    # Dashboard
    path('tenants/', views.tenant_list, name='tenant_list'),        # List tenants
    path('tenants/add/', views.add_tenant, name='add_tenant'),      # Add tenant
    path('tenants/<uuid:tenant_id>/', views.tenant_detail, name='tenant_detail'),  # Tenant details
    path('tenants/<uuid:tenant_id>/delete/', views.delete_tenant, name='delete_tenant'),  # Delete tenant
]
```

## Security Features

- **UUID Primary Keys**: Prevent enumeration attacks
- **User Isolation**: Tenants tied to specific property managers
- **Authentication Required**: All views require login
- **Cascade Deletion**: Safe cleanup of related documents
- **CSRF Protection**: All forms include CSRF tokens

## Integration Points

### With Insurance App
- Displays insurance document counts and status
- Links to verification workflows
- Shows expiring policies dashboard

### With Billing System
- Management commands analyze tenant counts
- Generates billing data for Stripe integration
- Historical reporting capabilities

## Development Notes

### Key Considerations
- All tenant operations respect user ownership
- UUIDs used throughout for security
- Comprehensive error handling and user feedback
- Optimized queries with select_related for performance

### Testing
- Model tests for validation and relationships
- View tests for authentication and permissions
- Form tests for data validation
- Management command tests for billing accuracy

### Future Enhancements
- Tenant import/export functionality
- Advanced filtering and sorting options
- Tenant communication features
- Integration with property management systems