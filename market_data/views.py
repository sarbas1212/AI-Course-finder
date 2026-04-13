from django.shortcuts import render
from .models import CareerMarketData


def career_list_view(request):
    """Public view of career market data."""
    careers = CareerMarketData.objects.all()
    return render(request, 'student/career_market.html', {'careers': careers})
