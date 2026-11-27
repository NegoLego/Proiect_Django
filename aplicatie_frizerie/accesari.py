from datetime import datetime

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
