# TenantTools - Insurance Management System

A Django-based web application for property managers to efficiently manage tenant insurance documentation and verification processes.

## Overview

TenantTools streamlines the insurance verification process for property management by providing:

- **Tenant Management**: Track prospective and current tenants with contact information
- **Insurance Requests**: Create secure one-time upload links for tenants to submit insurance documents
- **Document Verification**: Employee workflow for reviewing, editing, and approving insurance documents
- **Billing Integration**: Generate reports for charging $2/month per tenant via Stripe invoicing
- **Security**: All documents require authentication except for one-time tenant upload links

## Key Features

### 🏠 **Tenant Management**
- Add and manage tenant information (contact details, addresses)
- UUID-based IDs for security and privacy
- Associate tenants with property managers
- Delete tenants and all associated documents

### 📄 **Insurance Document Workflow**
- Create insurance requests with one-time upload tokens
- Secure document upload (PDF, JPG, PNG) via unique links
- Side-by-side document viewer and verification interface
- Edit document details during verification (policy numbers, dates, amounts)
- Approve, reject, or request corrections
- Track verification history with notes and timestamps

### 👥 **Employee Dashboard**
- View all tenants and their insurance status
- Queue of documents needing verification
- Expiring policies dashboard (30-day warning)
- Search and filter capabilities
- Admin interface for advanced management

### 💰 **Billing Management**
- Generate monthly billing reports by tenant count
- Export to CSV, JSON, or formatted tables
- Stripe invoice creation helpers with CLI commands
- Historical billing for any month
- Configurable pricing (default: $2/month per tenant)

### 🔒 **Security Features**
- Authentication required for all file access
- One-time upload tokens for tenant document submission
- UUID-based primary keys prevent enumeration attacks
- File organization by tenant ID
- No direct media URL access

## Technology Stack

- **Backend**: Django 5.2, Python 3.12
- **Frontend**: HTML5, Tailwind CSS, JavaScript
- **Database**: SQLite (development), PostgreSQL ready
- **File Storage**: Local storage (S3-ready architecture)
- **Authentication**: Django built-in auth system

## Quick Start

### Prerequisites
- Python 3.12+
- Django 5.2+
- pip and virtual environment

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd tenanttools
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install django djangorestframework python-decouple
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Main app: http://127.0.0.1:8000/
   - Admin interface: http://127.0.0.1:8000/admin/

## Usage Guide

### Basic Workflow

1. **Add Tenants**: Create tenant records with contact information
2. **Request Insurance**: Generate secure upload links for tenants
3. **Document Upload**: Tenants use one-time links to upload insurance documents
4. **Verification**: Employees review, edit if needed, and approve/reject documents
5. **Billing**: Generate monthly reports for Stripe invoicing

### Management Commands

#### Generate Billing Reports
```bash
# Current month billing
python manage.py generate_billing

# Specific month with CSV export
python manage.py generate_billing --month 2024-12 --format csv --output-file december_billing.csv

# Custom rate
python manage.py generate_billing --rate 3.50

# Include users with no tenants
python manage.py generate_billing --include-zero
```

#### Stripe Invoice Helper
```bash
# Get ready-to-use Stripe invoice instructions
python manage.py stripe_invoice_helper

# For specific month
python manage.py stripe_invoice_helper --month 2024-12
```

## Project Structure

```
tenanttools/
├── accounts/              # User authentication and management
├── insurance/             # Insurance document management
│   ├── models.py         # InsuranceDocument model
│   ├── views.py          # Upload, verification, management views
│   ├── forms.py          # Document forms
│   └── admin.py          # Django admin configuration
├── tenants/              # Tenant management and billing
│   ├── models.py         # Tenant model
│   ├── views.py          # Tenant CRUD operations
│   ├── management/       # Custom management commands
│   │   └── commands/
│   │       ├── generate_billing.py
│   │       └── stripe_invoice_helper.py
│   └── admin.py          # Django admin configuration
├── templates/            # HTML templates with Tailwind CSS
├── media/                # Uploaded insurance documents
├── tenanttools/          # Django project settings
└── manage.py            # Django management script
```

## API Endpoints

### Web Interface Routes

- `/` - Dashboard (requires login)
- `/accounts/login/` - User login
- `/accounts/signup/` - User registration
- `/tenants/` - Tenant list and management
- `/tenants/add/` - Add new tenant
- `/tenants/{id}/` - Tenant details and insurance documents
- `/insurance/` - All insurance documents
- `/insurance/unverified/` - Documents needing verification
- `/insurance/verify/{id}/` - Document verification interface
- `/insurance/upload/{token}/` - Public tenant upload (one-time token)

### File Access
- `/insurance/document/{id}/` - Authenticated document viewer
- All media files require authentication except one-time upload links

## Development

### Running Tests
```bash
python manage.py test
```

### Code Style
- Comprehensive docstrings for all classes and methods
- Type hints where applicable
- Tailwind CSS for styling
- Clean, semantic HTML structure

### Database Schema
- **Tenant**: Basic tenant information with UUID primary keys
- **InsuranceDocument**: Complete document lifecycle with verification tracking
- **User**: Django built-in user model for property managers/employees

## Deployment

### Production Considerations

1. **Environment Variables**
   ```env
   SECRET_KEY=production-secret-key
   DEBUG=False
   ALLOWED_HOSTS=yourdomain.com
   DATABASE_URL=postgresql://...
   ```

2. **Static Files**
   ```bash
   python manage.py collectstatic
   ```

3. **Database**
   - Use PostgreSQL in production
   - Set up regular backups
   - Monitor database performance

4. **File Storage**
   - Configure S3 or similar cloud storage
   - Update `insurance_upload_path` function
   - Set appropriate file permissions

5. **Security**
   - Enable HTTPS
   - Configure CSRF settings
   - Set up proper CORS if needed
   - Regular security updates

## Billing Integration

The system includes built-in billing management for Stripe:

- **Rate**: $2/month per tenant (configurable)
- **Reports**: Monthly tenant counts by user
- **Formats**: Table, CSV, JSON export
- **Stripe Integration**: Ready-to-use invoice creation commands

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For questions or support, please open an issue in the GitHub repository.

---

**TenantTools** - Simplifying insurance management for property managers.