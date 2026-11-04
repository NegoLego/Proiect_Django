## Descrierea entitatilor
SERVICIU (Entitatea principală – produsul/serviciul vândut)
    id_serviciu (INT, PK) – Identificatorul unic al serviciului.
    nume (VARCHAR) – Denumirea serviciului (ex: „Tuns Fade”, „Coafat Lejer”).
    descriere (TEXT) – Detalii despre procedură.
    pret (FLOAT) – Costul serviciului în RON.
    timp_estimat (INT) – Durata estimată în minute.
    cu_programare (BOOL) – Indică dacă serviciul necesită programare prealabilă (true/false).
    incercare_gratuita (BOOL) – Indică dacă prima ședință este gratuită pentru clienții noi (true pt. tuns, false pt. masaj capilar).
    dificultate (ENUM: 'Usor', 'Mediu', 'Avansat') – Nivelul de complexitate tehnică.
    data_introducerii (DATE) – Data la care serviciul a fost adăugat în catalog.
    etape_executie (VECTOR[STRING] – atribut multivaloare) – Lista ordonată a pașilor (ex: ['Spălat', 'Tuns', 'Clătit', 'Styling']).

TIP_SERVICIU (Entitatea de categorisire)
    id_tip (INT, PK) – Identificatorul categoriei.
    nume (VARCHAR) – Numele categoriei (ex: „Frizerie Bărbați”, „Styling Femei”, „Îngrijire Barbă”).
    descriere (TEXT) – Descrierea specificului categoriei.
    culoare (VARCHAR) – Codul HEX de culoare folosit pentru stilizarea în interfață (ex: #1E3A8A).
    sigla (VARCHAR) – Numele iconiței FontAwesome (ex: fa-scissors) sau calea către imagine.
    public_tinta (ENUM: 'Barbati', 'Femei') – Segmentul principal căruia i se adresează.

ANGAJAT
    id_angajat (INT, PK) – Identificatorul angajatului.
    nume_complet (VARCHAR) – Numele și prenumele frizerului/stilistului.
    specializare (ENUM: 'Junior Barber', 'Master Barber', 'Hair Stylist') – Gradul profesional.
    data_angajarii (DATE) – Data angajării în companie.
    salariu (FLOAT) – Salariul de bază.

PACHET (Oferte promoționale compuse din mai multe servicii)
    id_pachet (INT, PK) – Identificatorul pachetului.
    nume (VARCHAR) – Denumirea ofertei (ex: „Pachet Complet: Tuns + Bărbierit + Masaj”).
    discount_procent (FLOAT) – Procentul de reducere aplicat față de serviciile individuale.
    activ (BOOL) – Dacă oferta este disponibilă în prezent.
    data_expirare (DATE) – Data până la care pachetul este valabil.

PRODUS_COSMETIC (Consumabile folosite în timpul serviciilor)
    id_produs (INT, PK) – Identificatorul produsului.
    denumire (VARCHAR) – Numele produsului (ex: „Șampon Purificator”, „Ulei de Barbă”).
    brand (VARCHAR) – Producătorul cosmeticelor.
    cantitate_ml (INT) – Volumul recipientului în mililitri.
    vegan (BOOL) – Specifică dacă produsul are ingrediente 100% vegane.

SALON (Sediile fizice ale frizeriei)
    id_salon (INT, PK) – Identificatorul locației.
    nume_locatie (VARCHAR) – Numele punctului de lucru (ex: „Salon Victoriei”).
    adresa (VARCHAR) – Adresa fizică a salonului.
    telefon (VARCHAR) – Numărul de contact al recepției.

POST_LUCRU (Entitate slabă – scaunele/stațiile de tuns din interiorul unui salon)
    numar_scaun (INT, Cheie Parțială / Discriminator) – Numărul stației în cadrul salonului (ex: Scaunul 1, Scaunul 2).
    zona_salon (VARCHAR) – Amplasarea în salon (ex: „Parter - Zona Geam”, „Etaj - VIP”).
    are_scafa (BOOL) – Indică dacă postul de lucru are chiuvetă proprie pentru spălat părul.

## Relatiile dintre entitati
TIP_SERVICIU — SERVICIU (One-to-Many / 1:N prin relația Categorisește): O categorie conține mai multe servicii, dar un serviciu face parte dintr-o singură categorie.

SALON — ANGAJAT (One-to-Many / 1:N prin relația Lucrează_În): Un salon are mai mulți angajați, iar un angajat își desfășoară activitatea într-un singur salon de bază.

SALON — POST_LUCRU (One-to-Many / 1:N identificatoare prin relația Deține): Un salon dispune de mai multe posturi de lucru (scaune).

ANGAJAT — SERVICIU (Many-to-Many / M:N prin relația Prestează): Un angajat poate executa mai multe tipuri de servicii, iar un serviciu poate fi prestat de mai mulți angajați.

PACHET — SERVICIU (Many-to-Many / M:N prin relația Include): Un pachet promoțional grupează mai multe servicii (ex: tuns + masaj + bărbierit), iar același serviciu poate fi inclus în mai multe pachete diferite.

SERVICIU — PRODUS_COSMETIC (Many-to-Many / M:N prin relația Utilizează): Pentru realizarea unui serviciu se pot folosi mai multe produse cosmetice (șampon, balsam, ceară), iar un produs cosmetic poate fi utilizat în cadrul mai multor servicii.

## Justificarea entitatii slabe
Entitatea POST_LUCRU este o entitate slabă deoarece existența ei depinde complet de entitatea puternică SALON (dacă un salon se desființează, posturile de lucru din interiorul său nu mai există). În plus, atributul numar_scaun (ex: Scaunul nr. 1, Scaunul nr. 2) nu poate identifica unic un scaun la nivelul întregii companii (deoarece și Salonul A și Salonul B au „Scaunul nr. 1”), ci doar în combinație cu cheia primară id_salon a salonului de care aparține.
