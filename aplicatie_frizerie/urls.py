from django.urls import path, re_path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("info", views.info, name="info"),
    path("log", views.log, name="log"),
    path("istoric", views.istoric, name="istoric"),
    path("despre", views.despre, name="despre"),
    path("produse", views.produse, name="produse"),
    path("contact", views.contact, name="contact"),
    path("cos-virtual", views.cos_virtual, name="cos_virtual"),
    re_path(r"^accesare(?P<id>\d+)", views.info_accesare, name="info_accesare"),
    path("mail", views.mail, name="mail"),
    path("permisiuni", views.permisiuni, name="permisiuni"),
    path("produs/<int:pk>/", views.serviciu, name="serviciu"),
    path("categorii/<str:nume_categorie>", views.categorie, name="categorie"),
]
