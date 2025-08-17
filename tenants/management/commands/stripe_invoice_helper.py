from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db.models import Count
from django.utils import timezone
from datetime import datetime
from tenants.models import Tenant


class Command(BaseCommand):
    help = 'Generate Stripe invoice creation instructions for manual invoicing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--month',
            type=str,
            help='Month to generate billing for (YYYY-MM format, defaults to current month)',
        )
        parser.add_argument(
            '--rate',
            type=float,
            default=2.00,
            help='Rate per tenant per month (default: $2.00)',
        )
        parser.add_argument(
            '--min-charge',
            type=float,
            default=0.01,
            help='Minimum charge to create invoice for (default: $0.01)',
        )

    def handle(self, *args, **options):
        # Parse the month
        if options['month']:
            try:
                year, month = map(int, options['month'].split('-'))
                billing_month = datetime(year, month, 1)
            except ValueError:
                self.stdout.write(
                    self.style.ERROR('Invalid month format. Use YYYY-MM (e.g., 2024-01)')
                )
                return
        else:
            now = timezone.now()
            billing_month = datetime(now.year, now.month, 1)

        # Calculate the date range for the billing period
        next_month = billing_month.replace(month=billing_month.month + 1) if billing_month.month < 12 else billing_month.replace(year=billing_month.year + 1, month=1)
        
        # Get users with tenants
        users_to_bill = []
        users_with_tenants = User.objects.filter(
            tenant__created_at__lt=next_month
        ).annotate(
            tenant_count=Count('tenant')
        ).distinct()

        for user in users_with_tenants:
            if user.tenant_count > 0:
                monthly_charge = user.tenant_count * options['rate']
                if monthly_charge >= options['min_charge']:
                    users_to_bill.append({
                        'user': user,
                        'tenant_count': user.tenant_count,
                        'monthly_charge': monthly_charge
                    })

        # Sort by charge amount (highest first)
        users_to_bill.sort(key=lambda x: x['monthly_charge'], reverse=True)

        # Generate output
        month_name = billing_month.strftime('%B %Y')
        self.stdout.write(
            self.style.SUCCESS(f'STRIPE INVOICE CREATION GUIDE - {month_name}')
        )
        self.stdout.write('='*60)
        self.stdout.write(f'Rate: ${options["rate"]:.2f} per tenant per month')
        self.stdout.write(f'Total invoices to create: {len(users_to_bill)}')
        self.stdout.write('')

        total_revenue = 0
        for i, billing_info in enumerate(users_to_bill, 1):
            user = billing_info['user']
            tenant_count = billing_info['tenant_count']
            charge = billing_info['monthly_charge']
            total_revenue += charge

            self.stdout.write(f"INVOICE #{i}")
            self.stdout.write("-" * 30)
            self.stdout.write(f"Customer Email: {user.email}")
            self.stdout.write(f"Customer Name: {user.get_full_name() or user.username}")
            self.stdout.write(f"Amount: ${charge:.2f}")
            self.stdout.write(f"Description: TenantTools - {month_name} ({tenant_count} tenant{'s' if tenant_count != 1 else ''})")
            self.stdout.write(f"Due Date: {billing_month.replace(day=28).strftime('%Y-%m-%d')}")  # End of month
            
            # Stripe CLI command (if they want to use it)
            self.stdout.write("\nStripe CLI Command:")
            stripe_cmd = (f"stripe invoices create "
                         f"--customer-email '{user.email}' "
                         f"--description 'TenantTools - {month_name} ({tenant_count} tenant{'s' if tenant_count != 1 else ''})' "
                         f"--amount {int(charge * 100)} "  # Stripe uses cents
                         f"--currency usd")
            self.stdout.write(f"  {stripe_cmd}")
            
            self.stdout.write("")

        # Summary
        self.stdout.write('='*60)
        self.stdout.write(f"SUMMARY:")
        self.stdout.write(f"Total Invoices: {len(users_to_bill)}")
        self.stdout.write(f"Total Revenue: ${total_revenue:.2f}")
        self.stdout.write('='*60)

        # Instructions
        self.stdout.write("\nSTRIPE DASHBOARD INSTRUCTIONS:")
        self.stdout.write("1. Log into your Stripe Dashboard")
        self.stdout.write("2. Go to Billing > Invoices")
        self.stdout.write("3. Click 'Create invoice'")
        self.stdout.write("4. For each invoice above:")
        self.stdout.write("   - Enter customer email")
        self.stdout.write("   - Add line item with description and amount")
        self.stdout.write("   - Set due date")
        self.stdout.write("   - Send invoice")
        
        if len(users_to_bill) == 0:
            self.stdout.write(
                self.style.WARNING(f'No users found with tenants for {month_name}')
            )