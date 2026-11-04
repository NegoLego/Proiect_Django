from django.conf import settings


def procesare(request):
    return {
        "copyright": "© 2026 Frizeria Enola. Toate drepturile rezervate.",
        "firma": settings.DATE_FIRMA,
    }
