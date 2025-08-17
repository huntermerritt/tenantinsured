# Accounts App

The accounts app handles user authentication, registration, and account management for property managers and employees.

## Overview

This Django app provides:
- **User Registration**: Sign up for new property manager accounts
- **Authentication**: Login/logout functionality with custom views
- **User Management**: Account management for property managers

## Models

### User Model
Uses Django's built-in User model with additional functionality:
- Standard fields: username, email, password, first_name, last_name
- Permission system for employee access levels
- No custom fields - leverages Django's robust auth system

## Views

### CustomLoginView
Custom login view extending Django's LoginView.

**Features:**
- Custom template (`accounts/login.html`)
- Redirects authenticated users automatically
- Integrates with site-wide authentication flow
- Tailwind CSS styling

### signup_view
Function-based view for user registration.

**Features:**
- Creates new user accounts for property managers
- Auto-login after successful registration
- Success message feedback
- Redirects to dashboard after completion
- Uses custom SignUpForm for validation

**Security:**
- CSRF protection included
- Form validation and error handling
- Secure password requirements

## Forms

### SignUpForm
Custom registration form extending Django's UserCreationForm.

**Features:**
- Email field requirement
- Password confirmation
- Built-in validation
- Clean, professional styling
- Error handling and display

**Fields:**
- Username (required)
- Email (required)
- Password (required)
- Password confirmation (required)

## Templates

### login.html
Professional login interface with:
- Clean, minimal design using Tailwind CSS
- Email/username login support
- Password reset link integration
- Responsive layout
- Error message display
- Link to registration page

### signup.html
User registration interface with:
- Multi-field registration form
- Real-time validation feedback
- Password strength requirements
- Terms acceptance (if needed)
- Link back to login page
- Success/error message handling

## URL Patterns

```python
urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('signup/', views.signup_view, name='signup'),
]
```

## Authentication Flow

### Registration Process
1. User visits `/accounts/signup/`
2. Fills out registration form
3. Form validation (password strength, email format)
4. Account creation
5. Auto-login
6. Redirect to dashboard with success message

### Login Process
1. User visits `/accounts/login/`
2. Enters credentials
3. Authentication validation
4. Redirect to dashboard (or next parameter)
5. Session establishment

### Logout Process
1. User clicks logout (form submission for security)
2. Session termination
3. Redirect to login page

## Security Features

### Authentication Security
- CSRF protection on all forms
- Secure session management
- Password validation requirements
- Auto-redirect for authenticated users

### Form Security
- Server-side validation
- XSS protection through template escaping
- Secure form submission methods
- Error message sanitization

## Integration Points

### With Main Application
- Login redirect URL configured in settings (`LOGIN_REDIRECT_URL = '/'`)
- Logout redirect to login page
- User model relationship with Tenant and InsuranceDocument models

### With Django Auth System
- Leverages Django's built-in authentication
- Compatible with Django admin
- Supports permission system for employee roles

## Settings Configuration

### Required Settings
```python
LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/accounts/login/'
```

### Authentication Backends
- Uses Django's default ModelBackend
- Supports username or email login
- Password-based authentication

## User Experience Features

### Responsive Design
- Mobile-friendly layout
- Tailwind CSS for modern styling
- Consistent with application design
- Accessible form elements

### User Feedback
- Success messages after registration
- Clear error messages for failed attempts
- Loading states and transitions
- Helpful validation messages

## Development Notes

### Custom Extensions
- CustomLoginView adds redirect behavior
- SignUpForm extends base UserCreationForm
- Template inheritance for consistent styling

### Admin Integration
- Users appear in Django admin
- Standard user management features
- Permission and group management
- Staff/superuser designation

### Testing Considerations
- Test registration flow end-to-end
- Validate authentication security
- Check redirect behavior
- Test form validation scenarios

## Future Enhancements

### Planned Features
- Email verification for new accounts
- Password reset functionality
- Profile management pages
- Two-factor authentication option

### Advanced Features
- Role-based permissions for employees
- Company/organization grouping
- Advanced user preferences
- Audit logging for user actions

## Error Handling

### Common Scenarios
- Duplicate username/email registration
- Invalid login credentials
- Expired sessions
- CSRF token mismatches

### User-Friendly Messages
- Clear error descriptions
- Helpful suggestions for resolution
- Professional tone and styling
- Consistent message formatting