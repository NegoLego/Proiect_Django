import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html
from .models import (
    Serviciu,
    Tip_serviciu,
    Salon,
    Angajat,
    Pachet,
    Produs_cosmetic,
    Post_lucru,
)


class Tip_serviciuAdmin(admin.ModelAdmin):
    search_fields = ("^nume", "descriere")
    search_help_text = "Cautare la inceputul numelui si oriunde in descriere"


class ServiciuAdmin(admin.ModelAdmin):
    search_fields = ("^nume", "descriere")
    search_help_text = "Cautare la inceputul numelui si oriunde in descriere"
    list_filter = ("cu_programare", "dificultate")
    list_per_page = 5
    fieldsets = (
        (
            "Date generale",
            {
                "fields": (
                    "nume",
                    "descriere",
                    "pret",
                    "cu_programare",
                    "incercare_gratuita",
                    "dificultate",
                    "tip_serviciu",
                    "poza",
                    "stoc",
                    "taguri",
                )
            },
        ),
        (
            "Date optionale",
            {"fields": ("timp_estimat", "etape_executie"), "classes": ("collapse",)},
        ),
    )


class SalonAdmin(admin.ModelAdmin):
    search_fields = ("^nume", "adresa")
    search_help_text = (
        "Cautare insensitive dupa nume (la inceput) si dupa adresa (oriunde)"
    )


class AngajatAdmin(admin.ModelAdmin):
    list_display = ("nume", "email", "salariu", "nume_telefon_salon")
    search_fields = ("nume", "^email")
    search_help_text = (
        "Cautare insensitive dupa nume (oriunde) si dupa email (la inceput)"
    )
    ordering = ["-salariu", "nume"]
    actions = ["export_csv_angajati", "seteaza_salariu_minim"]

    @admin.display(
        description="Nume, telefon salon",
        ordering="salon",
        empty_value="Nu lucreaza inca",
    )
    def nume_telefon_salon(self, obj):
        if obj.salon.nume_locatie and obj.salon.telefon:
            return format_html(
                "<b>{}</b>, {}", obj.salon.nume_locatie, obj.salon.telefon
            )
        return None

    @admin.action(description="Exporta angajatii selectati in format CSV")
    def export_csv_angajati(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="angajati.csv"'

        writer = csv.writer(response)
        writer.writerow(["Nume", "Email", "Salariu"])

        for angajat in queryset:
            writer.writerow([angajat.nume, angajat.email, angajat.salariu])
        return response

    @admin.action(description="Ofera salariu minim (3500 lei)")
    def seteaza_salariu_minim(self, request, queryset):
        queryset.update(salariu=3500.0)


class PachetAdmin(admin.ModelAdmin):
    search_fields = ("nume", "=discount_procent")
    search_help_text = (
        "Cautare insensitive dupa nume (oriunde) si dupa discount (potrivire exacta)"
    )


class Produs_cosmeticAdmin(admin.ModelAdmin):
    search_fields = ("nume", "brand")
    search_help_text = "Cautare insensitive dupa nume si dupa brand (oriunde in string)"


class Post_lucruAdmin(admin.ModelAdmin):
    search_fields = ("=numar_scaun", "zona_salon")
    search_help_text = "Cautare dupa numar (potrivire exacta) si zona salon"


admin.site.register(Tip_serviciu, Tip_serviciuAdmin)
admin.site.register(Serviciu, ServiciuAdmin)
admin.site.register(Salon, SalonAdmin)
admin.site.register(Angajat, AngajatAdmin)
admin.site.register(Pachet, PachetAdmin)
admin.site.register(Produs_cosmetic, Produs_cosmeticAdmin)
admin.site.register(Post_lucru, Post_lucruAdmin)

admin.site.site_title = "Gestionare site"
admin.site.site_header = "Panou administrare site"
admin.site.index_title = "Bine ai venit in panoul de administrare"
admin.site.site_url = "/frizerie"
