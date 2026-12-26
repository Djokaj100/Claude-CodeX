# Scenario "Srbija Nemanjića": tekst naracije sa oznakama (isti jezik oznaka kao Granice: Y/D/S brojač, K kamera, C kartica, M tačka, O razlivanje, A strelica, X udar, Z blesak, F slika, G kraj slike)
import json, re
FULL = "[[K:21.3,42.3,17]]"; SRB = "[[K:20.6,43.3,8]]"
P = [
("hook", f"""[[D:1166-06-01]][[K:20.4,43.2,6.5]]Ovo je Srbija hiljadu sto šezdeset šeste godine: mala Raška [[K:20.3,43.1,5.6]]u planinama, [[K:21.5,42.3,13]]pod senkom Vizantije. [[D:1350-06-01]][[K:21.2,42.1,12.5]]A ovo je Srbija dvesta godina kasnije: carstvo [[A:~#ffd21f|20.4,44.3;21.0,42.0;22.4,38.6|2.2]]od Dunava do Grčke.
{FULL}Kako je jedna porodica, Nemanjići, napravila najveću državu Balkana, [[D:1460-06-01]]i kako je sve to nestalo? [[S:1166-06-01]][[C:SRBIJA NEMANJIĆA|1166 → 1459]]Pratimo svaku godinu, od hiljadu sto šezdeset šeste do pada Smedereva."""),
("raska", f"""[[K:20.4,43.2,6]][[Y:1166-06-02]][[M:20.47,43.13,RAS,1190-01-01]]Hiljadu sto šezdeset šeste Stefan Nemanja postaje [[C:VELIKI ŽUPAN|STEFAN NEMANJA · 1166.]]veliki župan Raške. [[K:20.0,43.1,5.2]]Njegova zemlja je mala: planine oko Rasa, između [[R:IBAR|20.75,42.9;20.6,43.15;20.6,43.45;20.7,43.72]]Ibra, [[R:LIM|19.85,42.62;19.78,42.92;19.65,43.2;19.45,43.42;19.3,43.6]]Lima i [[R:TARA|19.25,42.85;19.1,43.05;18.95,43.2;18.85,43.33]]Tare.
[[K:21.6,42.8,12.5]]Na istoku i jugu je moćna [[H:vz]]Vizantija, [[K:20.0,45.0,12]]na severu [[H:hu]]Ugarska, [[K:18.9,42.9,6.5]]a na zapadu primorske kneževine [[H:duk]]Duklja i [[H:hum]]Hum. [[K:20.6,43.0,5]]Nemanja prvo mora da se izbori sa svojom braćom, [[Y:1168-06-01]][[M:20.85,42.88,PANTINO,1172-01-01]][[X:20.85,42.88]][[Z:0.4]]i pobeđuje ih kod Pantina."""),
("sirenje", f"""[[K:21.0,43.8,9.5]][[Y:1180-09-24]]Kada hiljadu sto osamdesete umire vizantijski car Manojlo, [[Z:0.4]]Nemanja kreće. [[A:!#d0213a|20.7,43.3;21.8,43.3|2.4]][[A:!#2e8b3a|20.6,45.1;20.9,44.5|2.4]]Zajedno sa Ugrima udara na Vizantiju [[Y:1183-06-02]]i uzima [[M:21.9,43.32,NIŠ,1190-10-01]]Niš i dolinu Morave.
[[K:19.2,42.6,6]][[Y:1185-03-02]]Do hiljadu sto osamdeset pete osvaja Duklju i primorje, od [[M:18.77,42.42,KOTOR,1190-01-01]]Kotora do [[M:19.51,42.07,SKADAR,1190-01-01]]Skadra, [[K:18.9,42.75,7]]a Hum drži njegov brat Miroslav. [[C:IZLAZ NA MORE|1185.]]Raška prvi put izlazi na more.
[[K:21.3,43.3,7]][[Y:1190-08-30]]Vizantija uzvraća: [[A:!#9b3fbf|22.6,42.6;21.4,43.4|2.6]]hiljadu sto devedesete car Isak pobeđuje Nemanju [[X:21.3,43.45]][[Z:0.5]]na Moravi. [[Y:1190-09-02]]Srbija vraća Niš, [[K:19.8,43.0,8]]ali zadržava Zetu i primorje."""),
("hilandar", f"""[[K:23.6,41.2,8]][[Y:1196-03-25]]Hiljadu sto devedeset šeste Nemanja se povlači, zamonašuje se kao Simeon, [[K:24.15,40.4,4]][[M:24.15,40.35,HILANDAR,1196-06-01]]i sa sinom Savom podiže [[C:HILANDAR|SVETA GORA · 1198.]]Hilandar na Svetoj Gori. [[K:22.0,42.0,11]]Vlast dobija srednji sin, Stefan."""),
("kraljevina", f"""[[K:20.2,43.4,8.5]][[Y:1203-07-01]][[Y:1217-01-02]][[M:20.65,43.7,ŽIČA,1225-01-01]]Hiljadu dvesta sedamnaeste Stefan dobija krunu i postaje Prvovenčani, [[C:KRALJEVINA SRBIJA|STEFAN PRVOVENČANI · 1217.]][[H:rs]]prvi kralj Srbije. [[Y:1219-01-01]]Dve godine kasnije Sava izdejstvuje [[C:SRPSKA CRKVA|SAMOSTALNA · 1219.]]samostalnu Srpsku crkvu i postaje njen prvi arhiepiskop. Srbija sada ima i krunu i crkvu."""),
("srebro", f"""{FULL}[[Y:1276-06-01]]Sledećih šezdeset godina granice se malo pomeraju, ali Srbija se bogati. [[K:20.3,43.5,6]][[M:20.25,44.05,RUDNIK,1282-01-01]][[M:19.35,44.1,SREBRENICA,1282-01-01]]Kralj Uroš Prvi dovodi saske rudare, i iz rudnika kreće srebro koje puni državnu kasu."""),
("milutin", f"""[[K:21.0,42.4,8]][[Y:1282-06-02]][[M:21.43,42.0,SKOPLJE,1300-01-01]][[A:!#d0213a|20.9,42.8;21.4,42.05|2.2]]Hiljadu dvesta osamdeset druge kralj Milutin uzima Skoplje, i Srbija prvi put prelazi na jug, u Makedoniju.
[[K:20.2,44.4,7]][[Y:1284-06-02]][[M:20.46,44.82,BEOGRAD,1291-06-01]]Njegov brat Dragutin od Ugara dobija Beograd i Mačvu, [[Y:1291-06-02]]i vlada severom. [[K:21.4,42.0,7.5]]Milutin osvaja sever Makedonije, od [[M:20.52,41.52,DEBAR,1300-01-01]]Debra do [[M:22.19,41.74,ŠTIP,1300-01-01]]Štipa, [[Y:1299-04-01]]a mir sa Vizantijom potvrđuje ženidbom sa princezom Simonidom, [[C:MIR SA VIZANTIJOM|SIMONIDA · 1299.]]hiljadu dvesta devedeset devete."""),
("velbuzd", f"""[[K:22.5,42.4,6]][[Y:1316-03-13]][[Y:1330-07-28]][[M:22.69,42.28,VELBUŽD,1334-01-01]][[A:!#d0213a|21.9,42.4;22.6,42.3|1.8]]Hiljadu trista tridesete, [[X:22.69,42.28]][[Z:0.6]]kod Velbužda, [[C:BITKA KOD VELBUŽDA|28. JUL 1330.|T]]kralj Stefan Dečanski i njegov sin Dušan razbijaju bugarsku vojsku. [[K:21.6,42.6,11]]Bugarski car gine, a Srbija postaje najjača sila na Balkanu."""),
("dusan", f"""[[K:21.0,41.8,9]][[Y:1331-09-08]]Godinu dana kasnije [[C:STEFAN DUŠAN|KRALJ · 1331.]]Dušan preuzima presto, i kreće najveće širenje u istoriji Srbije. [[Y:1334-08-02]][[A:!#d0213a|21.3,41.8;20.85,41.15|2.0]]Osvaja Ohrid i Prilep, [[K:20.1,41.0,7.5]][[Y:1345-06-02]]pa Albaniju, [[K:23.2,41.2,7]][[Y:1345-09-26]][[A:!#d0213a|22.4,41.4;23.5,41.1|2.0]]a hiljadu trista četrdeset pete i [[M:23.55,41.09,SER,1346-01-01]]Ser.
[[K:21.43,42.0,5]][[Y:1346-04-16]][[M:21.43,42.0,SKOPLJE,1350-01-01]]Hiljadu trista četrdeset šeste, na Uskrs u Skoplju, [[C:SRPSKO CARSTVO|CAR SRBA I GRKA · 1346.]][[H:rs]]krunisan je za cara Srba i Grka, a Srpska crkva postaje patrijaršija.
[[K:21.6,39.6,9]][[Y:1348-06-02]][[O:21.0,40.6,3.0,l]][[A:!#d0213a|20.6,40.6;20.9,39.4|2.6]][[A:!#d0213a|21.8,40.5;22.2,39.4|2.6]]Do hiljadu trista četrdeset osme osvaja Epir i Tesaliju, [[Y:1349-05-21]]a godinu kasnije donosi [[C:DUŠANOV ZAKONIK|1349.]]Dušanov zakonik.
[[K:21.4,41.9,14]][[Y:1350-06-01]]Srbija se sada prostire [[A:~#ffd21f|20.4,44.3;21.0,42.0;22.4,38.6|2.4]]od Dunava do Korintskog zaliva, [[A:~#ffd21f|19.3,41.4;21.5,41.4;23.8,40.9|2.0]]i od Jadrana do Egejskog mora."""),
("raspad", f"""[[K:21.3,41.6,12]][[Y:1355-12-20]][[Z:0.6]]Ali hiljadu trista pedeset pete [[C:SMRT CARA DUŠANA|20. DECEMBAR 1355.]]Dušan iznenada umire. Carstvo nasleđuje devetnaestogodišnji Uroš, a velikaši su jači od njega.
[[K:21.6,39.6,7]][[Y:1356-01-02]][[H:rs,21.5,39.5]]Simeon uzima Epir i Tesaliju, [[K:21.8,41.4,7.5]][[Y:1365-06-02]]Vukašin i Uglješa Makedoniju, [[K:19.3,42.4,5]]Balšići Zetu, [[K:21.0,43.8,6.5]]a knez Lazar Pomoravlje. {FULL}[[C:RASPAD CARSTVA|1355–1371.]]Carstvo se raspada, deo po deo."""),
("marica", f"""[[K:25.0,41.8,8]][[Y:1371-09-26]][[M:26.15,41.73,MARICA,1372-06-01]][[A:%#8a1525|26.9,41.65;26.25,41.72|2.0]]Hiljadu trista sedamdeset prve, [[X:26.15,41.73]][[Z:0.9]]na reci Marici, [[C:MARIČKA BITKA|26. SEPTEMBAR 1371.|T]]Turci uništavaju vojsku braće Mrnjavčević. [[K:22.6,41.8,9]]Kralj Vukašin i despot Uglješa ginu, [[Y:1371-12-05]]a dva meseca kasnije umire i car Uroš, poslednji Nemanjić.
[[K:21.2,42.6,10]][[C:KRAJ DINASTIJE|1166–1371.]]Posle dvesta pet godina, dinastija Nemanjića je ugašena."""),
("kosovo", f"""[[K:21.0,43.4,7]][[Y:1385-06-01]][[M:21.33,43.58,KRUŠEVAC,1389-01-01]]Najjači srpski gospodar postaje [[H:rs,21.2,43.6]]knez Lazar. [[K:21.1,42.7,5]][[Y:1389-06-28]][[M:21.1,42.7,KOSOVO POLJE,1395-01-01]][[A:%#8a1525|22.1,42.4;21.25,42.65|2.2]]Hiljadu trista osamdeset devete, na Vidovdan, [[A:!#d0213a|21.1,43.3;21.05,42.8|1.8]]njegova vojska se [[X:21.1,42.7]][[Z:0.9]]na Kosovu [[C:KOSOVSKI BOJ|28. JUN 1389.|T]]sukobljava sa sultanom Muratom. [[K:21.0,43.2,9]]Ginu i Lazar i Murat, [[Y:1390-01-01]]a Srbija postaje [[C:TURSKI VAZAL|1389.]]turski vazal."""),
("despot", f"""[[K:22.0,42.5,13]][[Y:1396-01-01]]Lazarev sin Stefan bori se kao vazal, [[Y:1402-07-28]]ali hiljadu četiristo druge, posle turskog poraza kod Angore, dobija od Vizantije [[C:SRPSKA DESPOTOVINA|DESPOT STEFAN · 1402.]][[H:rs]]titulu despota.
[[K:20.6,44.5,6]][[Y:1403-06-02]][[M:20.46,44.82,BEOGRAD,1427-07-01]]Od Ugara dobija Beograd i tamo prenosi prestonicu, [[K:20.4,43.4,9]][[Y:1421-04-29]]i Srbija se još jednom podiže."""),
("smederevo", f"""[[K:20.8,44.55,7]][[Y:1427-07-20]]Hiljadu četiristo dvadeset sedme despot postaje [[C:ĐURAĐ BRANKOVIĆ|DESPOT · 1427.]]Đurađ Branković. Beograd mora da vrati Ugarskoj, [[K:20.93,44.6,4.5]][[M:20.93,44.66,SMEDEREVO,1460-01-01]]pa na Dunavu gradi novu prestonicu, Smederevo.
[[K:20.7,43.6,9]][[Y:1439-08-18]][[O:20.93,44.66,3.0,l]][[Z:0.7]]Hiljadu četiristo trideset devete Turci ga osvajaju [[C:PAD DESPOTOVINE|1439.]]i Despotovina nestaje, [[K:20.6,45.25,11]][[M:20.15,46.25,SEGEDIN,1445-06-01]]ali mirom u Segedinu, [[Y:1444-08-15]][[O:20.93,44.66,2.6,l]]hiljadu četiristo četrdeset četvrte, Đurađ je vraća."""),
("kraj", f"""[[K:20.9,43.8,8]][[Y:1453-05-29]]Ali vreme ističe. [[Y:1456-12-24]]Đurađ umire hiljadu četiristo pedeset šeste, [[K:20.93,44.6,6]][[Y:1459-06-20]][[O:21.4,43.6,3.2,l]][[Z:0.8]]a hiljadu četiristo pedeset devete [[C:PAD SMEDEREVA|20. JUN 1459.]]Smederevo se predaje Turcima. {FULL}Srednjovekovna Srbija nestaje sa mape."""),
("outro", f"""[[D:1350-06-01]][[K:21.2,41.8,12.5]]Za skoro trista godina mala Raška postala je carstvo, [[D:1460-06-01]]i nestala. [[K:21.0,42.6,10]]Ali manastiri, Zakonik i ime ostali su. Koji vladar je po vama bio najveći? Pišite u komentarima, i zapratite [[C:GEO BALKAN|ZAPRATI]]Geo Balkan za još ovakvih priča."""),
]
FOT = [("raska", "Stefan", 1, "nemanja_0|STEFAN NEMANJA|veliki župan · 1166.|L"), ("raska", "Rasa,", 1, "ras_0|STARI RAS|prestonica Raške|"),
       ("hilandar", "zamonašuje", 1, "hilandar_2|SVETI SIMEON|Nemanja kao monah|L"), ("hilandar", "Hilandar", 1, "hilandar_0|HILANDAR|Sveta Gora · 1198.|"),
       ("kraljevina", "Stefan", 1, "prvovencani_0|STEFAN PRVOVENČANI|prvi kralj · 1217.|L"), ("kraljevina", "krunu", 1, "prvovencani_1|ŽIČA|krunidbena crkva|"),
       ("kraljevina", "Sava", 1, "hilandar_1|SVETI SAVA|prvi arhiepiskop · 1219.|L"),
       ("srebro", "Kralj", 1, "uros1_0|SOPOĆANI|zadužbina Uroša I|"),
       ("milutin", "Milutin", 1, "milutin_0|KRALJ MILUTIN|1282–1321.|L"), ("milutin", "Dragutin", 1, "dragutin_0|KRALJ DRAGUTIN|freska, Arilje|"),
       ("milutin", "Simonidom,", 1, "milutin_1|SIMONIDA|kraljica · 1299.|L"),
       ("velbuzd", "kod", 1, "velbuzd_0|BITKA KOD VELBUŽDA|freska, Visoki Dečani|B"), ("velbuzd", "najjača", 1, "velbuzd_1|STEFAN DEČANSKI|kralj · 1321–1331.|L"),
       ("dusan", "Dušan", 1, "dusan_0|STEFAN DUŠAN|kralj i car · 1331–1355.|L"), ("dusan", "Dušanov", 1, "dusan_1|DUŠANOV ZAKONIK|prizrenski prepis|"),
       ("raspad", "Uroš,", 1, "uros5_0|CAR UROŠ|poslednji Nemanjić|L"), ("marica", "Kralj", 1, "marica_0|KRALJ VUKAŠIN|pao na Marici · 1371.|L"),
       ("kosovo", "knez", 1, "kosovo_1|KNEZ LAZAR|1371–1389.|L"), ("kosovo", "sukobljava", 1, "kosovo_0|KOSOVSKI BOJ|Adam Stefanović, 1870.|B"),
       ("kosovo", "Ginu", 1, "kosovo_2|SULTAN MURAT I|pao na Kosovu|"),
       ("despot", "Lazarev", 1, "despot_0|DESPOT STEFAN LAZAREVIĆ|1389–1427.|L"), ("despot", "Beograd", 1, "despot_1|BEOGRADSKA TVRĐAVA|Despotova kula|"),
       ("despot", "podiže.", 1, "despot_2|MANASIJA|zadužbina despota Stefana|"),
       ("smederevo", "Đurađ", 1, "smederevo_1|DESPOT ĐURAĐ BRANKOVIĆ|1427–1456.|L"), ("smederevo", "Smederevo.", 1, "smederevo_0|SMEDEREVSKA TVRĐAVA|1430.|"),
       ("outro", "manastiri,", 1, "nemanja_1|STUDENICA|zadužbina Stefana Nemanje|")]
def _ins(src, w, n, mk):
    parts = re.split(r"(\[\[.*?\]\]|\s+)", src); c = 0
    for i, p in enumerate(parts):
        if p == w:
            c += 1
            if c == n: parts[i] = mk + p; return "".join(parts)
    raise SystemExit(f"nema reči {w} #{n}")
P = [[k, " ".join(t.split())] for k, t in P]
TX = dict(json.load(open("tekst.json")))
for k, t in P: assert " ".join(re.sub(r"\[\[.*?\]\]", " ", t).split()) == TX[k], k
for fo in FOT:
    k_, w_, n_, mk_ = fo[:4]; j = next(i for i, (k, t) in enumerate(P) if k == k_); P[j][1] = _ins(P[j][1], w_, n_, f"[[F:{mk_}]]")
    if len(fo) > 4:
        k2, w2, n2 = fo[4]; j = next(i for i, (k, t) in enumerate(P) if k == k2); P[j][1] = _ins(P[j][1], w2, n2, "[[G:" + mk_.split("|")[0] + "]]")
json.dump({"naslov": "Srbija Nemanjića kroz svaku godinu, 1166 → 1459", "delovi": [{"id": k, "src": t} for k, t in P]}, open("sadrzaj.json", "w"), ensure_ascii=False, indent=1)
n = sum(len(re.sub(r"\[\[.*?\]\]", " ", t).split()) for _, t in P); print("reči", n)
