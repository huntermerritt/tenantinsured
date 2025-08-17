from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db.models import Count
from django.utils import timezone
from datetime import datetime, timedelta
import json
import csv
import io
from tenants.models import Tenant


class Command(BaseCommand):
    help = 'Generate billing information for Stripe invoicing based on tenant count'

    def add_arguments(self, parser):
        parser.add_argument(
            '--month',
            type=str,
            help='Month to generate billing for (YYYY-MM format, defaults to current month)',
        )
        parser.add_argument(
            '--format',
            type=str,
            choices=['table', 'csv', 'json'],
            default='table',
            help='Output format (default: table)',
        )
        parser.add_argument(
            '--rate',
            type=float,
            default=2.00,
            help='Rate per tenant per month (default: $2.00)',
        )
        parser.add_argument(
            '--include-zero',
            action='store_true',
            help='Include users with zero tenants in the output',
        )
        parser.add_argument(
            '--output-file',
            type=str,
            help='Save output to file instead of printing to console',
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
        
        self.stdout.write(
            self.style.SUCCESS(f'Generating billing for {billing_month.strftime("%B %Y")}')
        )
        self.stdout.write(f'Rate: ${options["rate"]:.2f} per tenant per month\n')

        # Get tenant counts by user for the billing period
        # We'll count tenants that existed during the billing month
        billing_data = []
        
        users_with_tenants = User.objects.filter(
            tenant__created_at__lt=next_month
        ).annotate(
            tenant_count=Count('tenant')
        ).distinct()

        if options['include_zero']:
            # Include all users, even those with no tenants
            all_users = User.objects.all()
            user_tenant_counts = {}
            
            for user in users_with_tenants:
                user_tenant_counts[user.id] = user.tenant_count
            
            for user in all_users:
                tenant_count = user_tenant_counts.get(user.id, 0)
                if tenant_count > 0 or options['include_zero']:
                    billing_data.append({
                        'user_id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'full_name': user.get_full_name() or user.username,
                        'tenant_count': tenant_count,
                        'monthly_charge': tenant_count * options['rate'],
                        'last_login': user.last_login.strftime('%Y-%m-%d') if user.last_login else 'Never'
                    })
        else:
            # Only include users with tenants
            for user in users_with_tenants:
                if user.tenant_count > 0:
                    billing_data.append({
                        'user_id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'full_name': user.get_full_name() or user.username,
                        'tenant_count': user.tenant_count,
                        'monthly_charge': user.tenant_count * options['rate'],
                        'last_login': user.last_login.strftime('%Y-%m-%d') if user.last_login else 'Never'
                    })

        # Sort by monthly charge (highest first)
        billing_data.sort(key=lambda x: x['monthly_charge'], reverse=True)

        # Calculate totals
        total_users = len(billing_data)
        total_tenants = sum(item['tenant_count'] for item in billing_data)
        total_revenue = sum(item['monthly_charge'] for item in billing_data)

        # Generate output based on format
        output = self.generate_output(billing_data, options['format'], {
            'billing_month': billing_month.strftime('%B %Y'),
            'rate': options['rate'],
            'total_users': total_users,
            'total_tenants': total_tenants,
            'total_revenue': total_revenue
        })

        # Output to file or console
        if options['output_file']:
            with open(options['output_file'], 'w', encoding='utf-8') as f:
                f.write(output)
            self.stdout.write(
                self.style.SUCCESS(f'Billing report saved to {options["output_file"]}')
            )
        else:
            self.stdout.write(output)

        # Print summary
        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('BILLING SUMMARY'))
        self.stdout.write('='*50)
        self.stdout.write(f'Total Users to Bill: {total_users}')
        self.stdout.write(f'Total Tenants: {total_tenants}')
        self.stdout.write(f'Total Monthly Revenue: ${total_revenue:.2f}')
        self.stdout.write('='*50)

    def generate_output(self, billing_data, format_type, summary):
        if format_type == 'json':
            return self.generate_json_output(billing_data, summary)
        elif format_type == 'csv':
            return self.generate_csv_output(billing_data, summary)
        else:
            return self.generate_table_output(billing_data, summary)

    def generate_table_output(self, billing_data, summary):
        output = []
        output.append(f"BILLING REPORT - {summary['billing_month']}")
        output.append("=" * 80)
        output.append("")
        
        # Header
        header = f"{'User ID':<8} {'Username':<15} {'Email':<25} {'Tenants':<8} {'Charge':<10} {'Last Login':<12}"
        output.append(header)
        output.append("-" * 80)
        
        # Data rows
        for item in billing_data:
            row = (f"{item['user_id']:<8} "
                   f"{item['username'][:14]:<15} "
                   f"{item['email'][:24]:<25} "
                   f"{item['tenant_count']:<8} "
                   f"${item['monthly_charge']:.2f}:<10 "
                   f"{item['last_login']:<12}")
            output.append(row)
        
        output.append("-" * 80)
        output.append(f"TOTAL: {summary['total_users']} users, {summary['total_tenants']} tenants, ${summary['total_revenue']:.2f}")
        
        return "\n".join(output)

    def generate_csv_output(self, billing_data, summary):
        output = io.StringIO()
        
        # Write header comment
        output.write(f"# Billing Report - {summary['billing_month']}\n")
        output.write(f"# Rate: ${summary['rate']:.2f} per tenant per month\n")
        output.write(f"# Total Users: {summary['total_users']}, Total Tenants: {summary['total_tenants']}, Total Revenue: ${summary['total_revenue']:.2f}\n")
        output.write("\n")
        
        # Write CSV data
        writer = csv.DictWriter(output, fieldnames=[
            'user_id', 'username', 'email', 'full_name', 'tenant_count', 'monthly_charge', 'last_login'
        ])
        writer.writeheader()
        writer.writerows(billing_data)
        
        return output.getvalue()

    def generate_json_output(self, billing_data, summary):
        data = {
            'billing_report': {
                'month': summary['billing_month'],
                'rate_per_tenant': summary['rate'],
                'summary': {
                    'total_users': summary['total_users'],
                    'total_tenants': summary['total_tenants'],
                    'total_revenue': summary['total_revenue']
                },
                'users': billing_data
            }
        }
        return json.dumps(data, indent=2)