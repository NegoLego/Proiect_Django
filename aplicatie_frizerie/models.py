from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import constraints
from django.urls import reverse
from django.conf import settings


class Tip_serviciu(models.Model):
    class Optiuni_public_tinta(models.IntegerChoices):
        BARBAT = 1, "Barbat"
        FEMEIE = 2, "Femeie"

    nume = models.CharField(max_length=64, unique=True)
    descriere = models.TextField(null=True)
    culoare = models.CharField(null=True)
    sigla = models.CharField(
        max_length=128, help_text="Numele iconitei FontAwesome sau calea catre imagine"
    )
    public_tinta = models.IntegerField(
        choices=Optiuni_public_tinta.choices,
    )

    def get_absolute_url(self):
        return reverse("categorie", kwargs={"nume_categorie": self.nume})

    class Meta:
        verbose_name_plural = "Tipuri serviciu"

    def __str__(self):
        return f"{self.nume}"


class Serviciu(models.Model):
    class Optiuni_dificultate(models.IntegerChoices):
        USOR = 1, "Usor"
        MEDIU = 2, "Mediu"
        AVANSAT = 3, "Avansat"

    nume = models.CharField(max_length=64, unique=True)
    descriere = models.TextField(null=True)
    pret = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        error_messages={
            "invalid": "Separati zecimalele folosind punct (Ex. 12.55)",
            "max_decimal_places": "Numarul maxim de zecimale este 2",
        },
    )
    timp_estimat = models.PositiveIntegerField(
        help_text="Durata estimativa in minute", null=True, blank=True
    )
    cu_programare = models.BooleanField(
        default=False,
        help_text="Se va marca doar daca este OBLIGATORIU sa se faca programare pt. acest serviciu",
    )
    incercare_gratuita = models.BooleanField(default=False)
    dificultate = models.IntegerField(
        choices=Optiuni_dificultate.choices,
        default=Optiuni_dificultate.MEDIU,
    )
    data_introducerii = models.DateTimeField(auto_now_add=True)
    etape_executie = ArrayField(
        base_field=models.CharField(max_length=32),
        help_text="Pasii principali pe scurt",
        null=True,
        blank=True,
    )
    poza = models.ImageField(upload_to="servicii/", null=True, blank=True)
    stoc = models.PositiveIntegerField(null=True)
    taguri = ArrayField(
        base_field=models.CharField(max_length=32), null=True, blank=True
    )

    tip_serviciu = models.ForeignKey(Tip_serviciu, on_delete=models.CASCADE, null=True)

    @property
    def are_stoc_redus(self):
        return self.stoc and self.stoc <= settings.STOC_MIN

    class Meta:
        ordering = ["data_introducerii"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gte=0),
                name="pret_pozitiv",
                violation_error_message="Pretul trebuie sa fie un numar pozitiv",
            )
        ]
        indexes = [models.Index(fields=["data_introducerii"], name="data_idx")]
        verbose_name_plural = "Servicii"

    def __str__(self):
        return f"{self.nume} ({self.pret} RON)"

    def get_absolute_url(self):
        return reverse("serviciu", kwargs={"pk": self.pk})


class Salon(models.Model):
    nume_locatie = models.CharField(max_length=64, unique=True)
    adresa = models.CharField(
        max_length=128,
        unique=True,
        error_messages={
            "max_length": "Adresa contine prea multe caractere. Maximul este 128."
        },
    )
    telefon = models.CharField(max_length=12)
    poza = models.ImageField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(telefon__contains="07"),
                name="telefon_mobil",
                violation_error_message="Numarul de telefon trebuie sa fie unul de mobil (07...)",
            )
        ]
        verbose_name_plural = "Saloane"

    def __str__(self):
        return f"Salon: {self.nume_locatie} de la: {self.adresa}"


class Angajat(models.Model):
    class Optiuni_specializare(models.IntegerChoices):
        JUNIOR = 1, "Junior Barber"
        MASTER = 2, "Master Barber"
        STYLIST = 3, "Hair Stylist"

    nume = models.CharField(max_length=64)
    email = models.EmailField(
        error_messages={"invalid": "Adresa de email invalida"}
    )  # acesta nu este in schema
    specializare = models.IntegerField(
        choices=Optiuni_specializare.choices,
        default=Optiuni_specializare.JUNIOR,
        error_messages={"invalid_choice": "Aceasta optiune nu este permisa"},
    )
    data_angajarii = models.DateField()
    salariu = models.FloatField()

    salon = models.ForeignKey(Salon, on_delete=models.SET_NULL, null=True)
    servicii = models.ManyToManyField(Serviciu, related_name="angajati")

    class Meta:
        ordering = ["nume"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(salariu__gt=0),
                name="salariu_pozitiv",
                violation_error_message="Salariul unui angajat trebuie sa fie mai mare decat 0.",
            )
        ]
        indexes = [
            models.Index(fields=["nume"], name="nume_idx"),
            models.Index(fields=["salariu"], name="salariu_idx"),
        ]
        verbose_name_plural = "Angajati"

    def __str__(self):
        return f"Angajat: {self.nume} cu salariul: {self.salariu}"


class Pachet(models.Model):
    nume = models.CharField(max_length=64, unique=True)
    discount_procent = models.FloatField()
    activ = models.BooleanField(
        default=True  # cand adaugam o oferta probabil ne dorim sa fie activa
    )
    data_expirare = models.DateField(null=True, blank=True)
    servicii = models.ManyToManyField(Serviciu, related_name="pachete")

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(discount_procent__gt=0)
                & models.Q(discount_procent__lte=100),
                name="limite_procent",
                violation_error_message="Procentul reducerii trebuie sa fie un numar intre 0 si 100",
            )
        ]
        verbose_name_plural = "Pachete"

    def __str__(self):
        return f"Pachet: {self.nume} cu discount: {self.discount_procent}%"


class Produs_cosmetic(models.Model):
    nume = models.CharField(
        max_length=64,
        unique=True,
        error_messages={"unique": "Exista deja un produs cu acest nume"},
    )
    brand = models.CharField(max_length=32)
    cantitate_ml = models.PositiveIntegerField()
    vegan = models.BooleanField(
        default=False, help_text="Doar daca eticheta confirma acest lucru"
    )

    servicii = models.ManyToManyField(Serviciu, related_name="produse_cosmetice")

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(cantitate_ml__gt=0),
                name="cantitate_valida",
                violation_error_message="Cantitatea unui produs trebuie sa fie un numar pozitiv",
            )
        ]
        indexes = [models.Index(fields=["brand"], name="brand_idx")]
        verbose_name_plural = "Produse cosmetice"

    def __str__(self):
        return f"Produs cosmetic: {self.nume} de la: {self.brand}"


class Post_lucru(models.Model):
    salon = models.ForeignKey(Salon, on_delete=models.CASCADE)
    numar_scaun = models.PositiveIntegerField()
    zona_salon = models.CharField(
        max_length=64, default="Parter", blank=True
    )  # ex. parter, etaj - VIP
    are_scafa = models.BooleanField(default=False, help_text="Chiuveta pentru spalat")

    class Meta:
        verbose_name_plural = "Posturi de lucru"
        constraints = [
            models.UniqueConstraint(
                fields=["salon_id", "numar_scaun"], name="unique_scaun_per_salon"
            )
        ]

    def __str__(self):
        return f"Post lucru: {self.numar_scaun} din salonul: {self.salon}"
