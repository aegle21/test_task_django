import datetime

from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from db.models import Table, Booking
from datetime import datetime, timedelta
import json


def index(request):
    return render(request, "index.html", {"data": 123})


def parse_date(date_str):
    """parse DD.MM.YYYYTHH:MM or YYYY-MM-DDTHH:MM"""
    for fmt in ("%d.%m.%YT%H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            pass
    return None


@csrf_exempt
def booking(request):
    """ GET: return all tables """
    if request.method == "GET":
        date_str = request.GET.get("date")

        if not date_str:
            return JsonResponse({
                "tables": [{"id": i.id, "name": i.name} for i in Table.objects.all()]
            })

        """ 
        GET + querry param: returns a list of available tables for a given date ± 2 hours. "date": "01.07.2023T20:00"
        """
        dt = parse_date(date_str)
        if not dt:
            return HttpResponseBadRequest("Invalid date format")

        start = dt - timedelta(hours=2)
        end = dt + timedelta(hours=2)

        reserved_ids = Booking.objects.filter(
            date__gte=start,
            date__lte=end
        ).values_list("table_id", flat=True)

        available = Table.objects.exclude(id__in=reserved_ids)

        return JsonResponse({
            "tables": [{"id": t.id, "name": t.name} for t in available]
        })

    """ POST: Create new booking """
    if request.method == "POST":
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return HttpResponseBadRequest("Invalid JSON")

        required = ["client_name", "client_phone", "date", "table"]
        for field in required:
            if field not in data:
                return HttpResponseBadRequest(f"Missing field: {field}")

        dt = parse_date(data["date"])
        if not dt:
            return HttpResponseBadRequest("Invalid date format")

        try:
            table = Table.objects.get(id=data["table"])
        except Table.DoesNotExist:
            return HttpResponseBadRequest("Invalid table ID")

        conflict = Booking.objects.filter(
            table=table,
            date__gte=dt - timedelta(hours=2),
            date__lte=dt + timedelta(hours=2),
        )

        if conflict.exists():
            return JsonResponse(
                {"error": "Table already booked in this time window"},
                status=409
            )

        reservation = Booking.objects.create(
            table=table,
            client_name=data["client_name"],
            client_phone=data["client_phone"],
            date=dt,
        )

        return JsonResponse({
            "id": reservation.id,
            "client_name": reservation.client_name,
            "client_phone": reservation.client_phone,
            "date": reservation.date.isoformat(),
            "table": reservation.table.id,
        }, status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)
