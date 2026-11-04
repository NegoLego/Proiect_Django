from django.contrib import admin
from .models import (
    Serviciu,
    Tip_serviciu,
    Salon,
    Angajat,
    Pachet,
    Produs_cosmetic,
    Post_lucru,
)

admin.site.register(Tip_serviciu)
admin.site.register(Serviciu)
admin.site.register(Salon)
admin.site.register(Angajat)
admin.site.register(Pachet)
admin.site.register(Produs_cosmetic)
admin.site.register(Post_lucru)
