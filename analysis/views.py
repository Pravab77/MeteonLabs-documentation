
from django.http import JsonResponse
from django.shortcuts import render

from .ibtracs import list_events
from .services import DISTRICTS, get_analysis, is_known_event


def home(request):
    return render(request, "index.html")


def health(request):
    return JsonResponse({"status": "ok"})


def events(request):
    """The cyclone list for the dropdown: live forecast first, then past cyclones near Odisha."""
    items = [{"id": "live", "label": "Live forecast (ECMWF)"}]

    try:
        for e in list_events(list(DISTRICTS.values())):
            items.append({
                "id": e["id"],
                "label": f'{e["name"]} ({e["season"]}), strongest {e["peakKmh"]} km/h'
            })
    except Exception:
        # IBTrACS could not be downloaded: fall back to the built-in Fani track
        items.append({
            "id": "fani-2019",
            "label": "Cyclone Fani (2019)"
        })

    return JsonResponse({"events": items})


def analysis(request):
    district = request.GET.get("district", "")
    event = request.GET.get("event", "")

    if district not in DISTRICTS:
        return JsonResponse({"error": "Unknown district"}, status=400)

    try:
        known = is_known_event(event)
    except Exception:
        known = False

    if not known:
        return JsonResponse({"error": "Unknown event"}, status=400)

    return JsonResponse(get_analysis(district, event))
