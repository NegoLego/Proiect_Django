from django.shortcuts import render
from django.http import HttpResponse
from datetime import datetime
from .models import Serviciu
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

ZILE_RO = ["Luni", "Marți", "Miercuri", "Joi", "Vineri", "Sâmbătă", "Duminică"]
LUNI_RO = [
    "Ianuarie",
    "Februarie",
    "Martie",
    "Aprilie",
    "Mai",
    "Iunie",
    "Iulie",
    "August",
    "Septembrie",
    "Octombrie",
    "Noiembrie",
    "Decembrie",
]

FORMAT_IMPLICIT_RO = "%A, %d %B %Y. %H:%M:%S"


def formateaza_data_ro(dt: datetime, format_str: str = FORMAT_IMPLICIT_RO) -> str:
    zi_saptamana = ZILE_RO[dt.weekday()]
    nume_luna = LUNI_RO[dt.month - 1]

    rezultat = (
        format_str.replace("%A", zi_saptamana)
        .replace("%a", zi_saptamana[:2])
        .replace("%B", nume_luna)
        .replace("%b", nume_luna[:3])
    )

    formatted = dt.strftime(rezultat)
    return formatted


class Accesare:
    contor = 0

    def __init__(self, ip_client, parametri={}, url=""):
        self.id = Accesare.contor
        Accesare.contor += 1
        self.ip_client = ip_client
        self.url = url
        self.parametri = parametri
        self.data = datetime.now()

    def __str__(self):
        return f"""
            Accesare.
            url: {self.string_url()}
            pagina: {self.pagina()}
            data: {self.calculeaza_data()}
            lista_parametri: {self.lista_parametri()}
            id: {self.id} 
            ip client: {self.ip_client}"""

    def lista_parametri(self):
        return [(k, val) for k, v_list in self.parametri.lists() for val in v_list]

    def string_url(self):
        return (
            self.url + "/" + "&".join([f"{k}={v}" for k, v in self.parametri.items()])
        )

    def pagina(self):
        return self.url.split("/")[-1] or 'Home ("/")'

    def calculeaza_data(self, format=FORMAT_IMPLICIT_RO, tip_string=""):
        if tip_string == "element":
            return "<p>" + formateaza_data_ro(self.data, format) + "</p>"
        return formateaza_data_ro(self.data, format)

    def get_propr(self, propr_list) -> list[str]:
        propr = []
        if "url" in propr_list:
            propr.append(self.string_url())
        if "pagina" in propr_list:
            propr.append(self.pagina())
        if "data" in propr_list:
            propr.append(self.calculeaza_data())
        if "lista_parametri" in propr_list:
            propr.append(self.lista_parametri())
        if "id" in propr_list:
            propr.append(self.id)
        if "ip" in propr_list:
            propr.append(self.ip_client)

        return propr


accesari: list[Accesare] = []


def stocheaza_accesare(request):
    url = request.path
    parametri = request.GET

    accesare = Accesare(request.ip, parametri, url)
    accesari.append(accesare)

    print(str(accesare))
    return accesare


def index(request):
    stocheaza_accesare(request)
    return render(request, "home.html")


def info(request):
    accesare = stocheaza_accesare(request)
    parametri = accesare.parametri
    element_data = accesare.calculeaza_data()
    if parametri.get("data") == "zi":
        element_data = accesare.calculeaza_data("%A, %d %B %Y")
    elif parametri.get("data") == "timp":
        element_data = accesare.calculeaza_data("%H:%M:%S")

    return render(request, "info.html", {"element_data": element_data})


def log(request):
    accesare = stocheaza_accesare(request)
    parametri = accesare.parametri

    accesari_afis = accesari
    numar_afis = None
    eroare_afis = None
    tabel_afis = None

    ultimele = parametri.get("ultimele")
    if ultimele:
        try:
            ultimele = int(ultimele)
            if ultimele > len(accesari):
                accesari_afis = accesari[-ultimele:]
                eroare_afis = f"Exista doar {len(accesari)} accesari fata de cele {ultimele} cerute"

            else:
                accesari_afis = accesari[-ultimele:]

        except (ValueError, TypeError):
            eroare_afis = "Valoare invalida pentru parametrul 'ultimele'"

    iduri_params = parametri.getlist("iduri")
    if iduri_params:
        dubluri = parametri.get("dubluri")
        iduri = None
        if dubluri == "True" or dubluri == "true":
            iduri = []
            for id_param in iduri_params:
                iduri_crt = id_param.split(",")
                iduri.extend([int(x) for x in iduri_crt if int(x) < len(accesari)])
        else:
            iduri = set()
            for id_param in iduri_params:
                iduri_crt = id_param.split(",")
                for x in iduri_crt:
                    if int(x) < len(accesari):
                        iduri.add(int(x))

        accesari_afis = [accesari[i] for i in iduri]

    tabel = parametri.get("tabel")
    if tabel:
        tabel = tabel.split(",")
        print("Tabel:")
        print(tabel)
        if tabel[0] == "tot":
            tabel = ["url", "pagina", "data", "lista_parametri", "id", "ip"]
        tabel_afis = [acc.get_propr(tabel) for acc in accesari_afis]

    pages = {}
    for acc in accesari:
        if acc.pagina() in pages:
            pages[acc.pagina()] += 1
        else:
            pages[acc.pagina()] = 1

    most_acc = None
    most_acc_nr = 0
    least_acc = None
    least_acc_nr = 9999
    for page, nr in pages.items():
        if nr > most_acc_nr:
            most_acc_nr = nr
            most_acc = page
        if nr < least_acc_nr:
            least_acc_nr = nr
            least_acc = page

    accesari_param = parametri.get("accesari")
    if accesari_param != "detalii":
        accesari_afis = [
            f"Ip: {acc.ip_client}, Pagina: {acc.pagina()}" for acc in accesari_afis
        ]
        if accesari_param == "nr":
            numar_afis = len(accesari)

    return render(
        request,
        "log.html",
        {
            "accesari": accesari_afis,
            "numar": numar_afis,
            "eroare": eroare_afis,
            "parametri": accesare.lista_parametri() or ["Niciun parametru"],
            "tabel": tabel_afis,
            "etichete_tabel": tabel,
            "most_accesed": most_acc,
            "least_accesed": least_acc,
        },
    )


def istoric(request):
    stocheaza_accesare(request)
    return render(request, "istoric.html")


def despre(request):
    stocheaza_accesare(request)
    return render(request, "despre.html")


def info_accesare(request, id):
    stocheaza_accesare(request)
    accesare = None
    id = int(id)
    for acc in accesari:
        if acc.id == id:
            accesare = acc

    return render(request, "accesare.html", {"accesare": accesare})


def produse(request):
    stocheaza_accesare(request)

    nrPagina = request.GET.get("pagina", 1)
    # veti trata situatia in care nu e dat un numar intreg
    produse = Serviciu.objects.all()
    paginator = Paginator(produse, 4)
    mesajEroare = None
    try:
        obPagina = paginator.page(nrPagina)
    except EmptyPage:
        obPagina = None
        mesajEroare = "Nu mai sunt produse"
    except PageNotAnInteger:
        obPagina = None
        mesajEroare = "Parametrul 'pagina' trebuie sa aiba valoarea intreaga"

    return render(
        request,
        "produse.html",
        {"pagina": obPagina, "eroare": mesajEroare},
    )


def contact(request):
    stocheaza_accesare(request)
    return render(request, "in_lucru.html")


def cos_virtual(request):
    stocheaza_accesare(request)
    return render(request, "in_lucru.html")
