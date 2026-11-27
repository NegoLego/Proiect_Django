from django.conf import settings

from aplicatie_frizerie.models import Tip_serviciu


def procesare(request):
    categorii = Tip_serviciu.objects.filter(serviciu__isnull=False).distinct()
    return {
        "copyright": "© 2026 Frizeria Enola. Toate drepturile rezervate.",
        "firma": settings.DATE_FIRMA,
        "categorii": categorii
    }
