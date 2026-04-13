"""
Management command to seed CareerMarketData with initial data.
Usage: python manage.py load_market_data
"""
from django.core.management.base import BaseCommand
from market_data.models import CareerMarketData


MARKET_DATA = [
    {"career_name": "Software Developer", "demand_score": 92, "average_salary": 1200000, "growth_rate": 22.0, "trend": "RISING", "source": "NASSCOM 2025"},
    {"career_name": "Data Scientist", "demand_score": 90, "average_salary": 1400000, "growth_rate": 28.0, "trend": "RISING", "source": "LinkedIn Jobs Report 2025"},
    {"career_name": "AI/ML Engineer", "demand_score": 95, "average_salary": 1800000, "growth_rate": 35.0, "trend": "RISING", "source": "Gartner 2025"},
    {"career_name": "Cloud Architect", "demand_score": 88, "average_salary": 2000000, "growth_rate": 20.0, "trend": "RISING", "source": "AWS Industry Report"},
    {"career_name": "Cybersecurity Analyst", "demand_score": 87, "average_salary": 1100000, "growth_rate": 18.0, "trend": "RISING", "source": "ISC2 Report 2025"},
    {"career_name": "Full Stack Developer", "demand_score": 85, "average_salary": 1000000, "growth_rate": 15.0, "trend": "STABLE", "source": "Stack Overflow Survey"},
    {"career_name": "DevOps Engineer", "demand_score": 86, "average_salary": 1300000, "growth_rate": 21.0, "trend": "RISING", "source": "Puppet State of DevOps"},
    {"career_name": "Product Manager", "demand_score": 80, "average_salary": 1600000, "growth_rate": 12.0, "trend": "STABLE", "source": "Glassdoor India"},
    {"career_name": "UX/UI Designer", "demand_score": 78, "average_salary": 900000, "growth_rate": 14.0, "trend": "STABLE", "source": "Dribbble Report"},
    {"career_name": "Business Analyst", "demand_score": 76, "average_salary": 850000, "growth_rate": 10.0, "trend": "STABLE", "source": "Indeed India"},
    {"career_name": "Blockchain Developer", "demand_score": 70, "average_salary": 1500000, "growth_rate": 25.0, "trend": "RISING", "source": "Web3 Jobs Report"},
    {"career_name": "Database Administrator", "demand_score": 65, "average_salary": 800000, "growth_rate": 5.0, "trend": "STABLE", "source": "BLS Data"},
    {"career_name": "Mobile App Developer", "demand_score": 82, "average_salary": 950000, "growth_rate": 13.0, "trend": "STABLE", "source": "Statista 2025"},
    {"career_name": "Data Engineer", "demand_score": 89, "average_salary": 1350000, "growth_rate": 26.0, "trend": "RISING", "source": "LinkedIn Emerging Jobs"},
    {"career_name": "Network Engineer", "demand_score": 60, "average_salary": 700000, "growth_rate": 3.0, "trend": "DECLINING", "source": "CompTIA Report"},
    {"career_name": "Chartered Accountant", "demand_score": 75, "average_salary": 1000000, "growth_rate": 8.0, "trend": "STABLE", "source": "ICAI Data"},
    {"career_name": "Digital Marketing Specialist", "demand_score": 74, "average_salary": 600000, "growth_rate": 16.0, "trend": "RISING", "source": "HubSpot Report"},
    {"career_name": "Mechanical Engineer", "demand_score": 58, "average_salary": 550000, "growth_rate": 2.0, "trend": "DECLINING", "source": "BLS Data"},
    {"career_name": "Civil Engineer", "demand_score": 55, "average_salary": 500000, "growth_rate": 1.0, "trend": "STABLE", "source": "BLS Data"},
    {"career_name": "Research Scientist", "demand_score": 72, "average_salary": 1100000, "growth_rate": 11.0, "trend": "STABLE", "source": "Nature Jobs"},
]


class Command(BaseCommand):
    help = 'Load initial career market data'

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        for entry in MARKET_DATA:
            obj, created = CareerMarketData.objects.update_or_create(
                career_name=entry['career_name'],
                defaults={
                    'demand_score': entry['demand_score'],
                    'average_salary': entry['average_salary'],
                    'growth_rate': entry['growth_rate'],
                    'trend': entry['trend'],
                    'source': entry.get('source', ''),
                }
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Market data loaded: {created_count} created, {updated_count} updated'
            )
        )
