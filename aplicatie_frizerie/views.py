from http.client import HTTPResponse
from django.core.mail import send_mail
from django.shortcuts import render
from django.http import HttpResponse
from .models import Serviciu, Tip_serviciu
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .accesari import accesari
from django.contrib.auth.models import User, Permission
from django.conf import settings


def index(request):
    return render(request, "aplicatie_frizerie/home.html")


def info(request):
    parametri = request.accesare.parametri
    element_data = request.accesare.calculeaza_data()
    if parametri.get("data") == "zi":
        element_data = request.accesare.calculeaza_data("%A, %d %B %Y")
    elif parametri.get("data") == "timp":
        element_data = request.accesare.calculeaza_data("%H:%M:%S")

    return render(
        request, "aplicatie_frizerie/info.html", {"element_data": element_data}
    )


def log(request):
    parametri = request.accesare.parametri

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
        "aplicatie_frizerie/log.html",
        {
            "accesari": accesari_afis,
            "numar": numar_afis,
            "eroare": eroare_afis,
            "parametri": request.accesare.lista_parametri() or ["Niciun parametru"],
            "tabel": tabel_afis,
            "etichete_tabel": tabel,
            "most_accesed": most_acc,
            "least_accesed": least_acc,
        },
    )


def istoric(request):
    return render(request, "aplicatie_frizerie/istoric.html")


def despre(request):
    return render(request, "aplicatie_frizerie/despre.html")


def info_accesare(request, id):
    accesare = None
    id = int(id)
    for acc in accesari:
        if acc.id == id:
            accesare = acc

    return render(request, "aplicatie_frizerie/accesare.html", {"accesare": accesare})


def process_produse_endpoint(request, categorie=None):
    nrPagina = request.GET.get("pagina", 1)
    order = request.GET.get("sort", "a")
    column = request.GET.get("column", "nume")
    taguri = request.GET.get("taguri", "")

    produse = Serviciu.objects.all()
    if categorie:
        produse = Serviciu.objects.filter(tip_serviciu__nume=categorie)

    lista_taguri = list(set(t for t in taguri.split(",") if t))

    if lista_taguri:
        produse = produse.filter(taguri__contains=lista_taguri)

    column_with_order = f"-{column}" if order == "d" else column
    produse = produse.order_by(column_with_order)

    paginator = Paginator(produse, settings.PROD_PER_PAG)
    mesajEroare = None
    try:
        obPagina = paginator.page(nrPagina)
    except EmptyPage:
        obPagina = None
        mesajEroare = "Nu mai sunt produse"
    except PageNotAnInteger:
        obPagina = None
        mesajEroare = "Parametrul 'pagina' trebuie sa aiba valoarea intreaga"

    lista_fara = [",".join([x for x in lista_taguri if x != y]) for y in lista_taguri]
    taguri_si_linkuri = list(zip(lista_taguri, lista_fara))

    return {
            "pagina": obPagina,
            "eroare": mesajEroare,
            "column": column,
            "order": order,
            "lista_taguri": lista_taguri,
            "string_taguri": ",".join(lista_taguri),
            "taguri_si_linkuri": taguri_si_linkuri
        }


def produse(request):
    template_dict = process_produse_endpoint(request)

    return render(
        request,
        "aplicatie_frizerie/produse.html",
        template_dict
    )


def contact(request):
    return render(request, "aplicatie_frizerie/in_lucru.html")


def cos_virtual(request):
    return render(request, "aplicatie_frizerie/in_lucru.html")


def mail(request):
    send_mail(
        "Salut",
        "Ai primit acest mail de la Django",
        "mangoDjangoFMI@gmail.com",
        ["mangoDjangoFMI@gmail.com"],
    )
    return HttpResponse(b"<html><body><h2>E-mail ul a fost trimis</h2></body></html>")


def permisiuni(request):
    user = User.objects.get(username="Costica")
    return render(
        request,
        "aplicatie_frizerie/permisiuni.html",
        {
            "addServiciu": user.has_perm("aplicatie_frizerie.add_serviciu"),
            "deleteServiciu": user.has_perm("aplicatie_frizerie.delete_serviciu"),
            "addGroup": user.has_perm("auth.add_group"),
            "deleteGroup": user.has_perm("auth.delete_group"),
        },
    )


def serviciu(request, pk):
    serviciu_selectat = Serviciu.objects.get(id=pk)

    if not serviciu_selectat:
        return render(request, "aplicatie_frizerie/404.html")

    servicii_similare = (
        Serviciu.objects.filter(tip_serviciu=serviciu_selectat.tip_serviciu)
        .exclude(pk=serviciu_selectat.pk)
        .order_by("?")[:3]
    )

    return render(
        request,
        "aplicatie_frizerie/serviciu.html",
        {"serviciu": serviciu_selectat, "servicii_similare": servicii_similare},
    )

def categorie(request, nume_categorie: str):
    nume_categorie = nume_categorie.capitalize()
    context = process_produse_endpoint(request, categorie=nume_categorie)

    tip_serviciu = Tip_serviciu.objects.filter(nume=nume_categorie).first()
    descriere = tip_serviciu.descriere if tip_serviciu else None

    context.update(
        {
            "nume_categorie": nume_categorie,
            "informatii_suplimentare": descriere,
            "icon_categorie": tip_serviciu.sigla
        }
    )

    return render(request, "aplicatie_frizerie/produse.html", context)
