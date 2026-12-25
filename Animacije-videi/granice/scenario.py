# Scenario: tekst naracije sa oznakama [[Y:datum]] (brojač godina stiže do datuma na sledećoj reči), [[D:datum]] (skok),
# [[K:lon,lat,širina°]] (kamera), [[C:NASLOV|podnaslov]] (kartica), [[M:lon,lat,natpis,do]] (pulsirajuća tačka do datuma)
import json
FULL = "[[K:21.5,43.2,21]]"
P = [
("hook", f"""[[D:1800-06-01]]{FULL}Ovo je Balkan hiljadu osamstote [[Y:1800-06-01]]godine. Ovo je Balkan [[Y:2025-06-01]]danas. [[E:1800-06-01|tr,hbk]]Između ove dve mape nestala su dva carstva,
[[P:si,hr,ba,rs,me,mk,al,bg,ro,md,gr,hu,tr]]rodilo se više od deset država, [[Y:2025-06-01]]a granice su se pomerale skoro svake decenije. [[S:1800-06-01]][[C:GRANICE BALKANA|1800 → DANAS]]Pratićemo svaku godinu, od hiljadu osamstote do danas."""),
("p1800", f"""[[Y:1800-06-02]]Hiljadu osamstota. [[H:tr,28.97,41.01]]Skoro ceo Balkan je u rukama [[C:OSMANSKO CARSTVO|1800.]]Osmanskog carstva, od Bosne do Grčke.
Severno od Save i Dunava vlada [[H:hbk,19.04,47.5]][[C:HABZBURŠKA MONARHIJA|BEČ]]Habzburška monarhija. Na jadranskoj obali [[K:18.1,42.75,6]]još postoji slobodna [[H:du]][[C:DUBROVAČKA REPUBLIKA|SLOBODNA]]Dubrovačka republika,
[[K:19.3,42.6,6]]a [[H:me0]]Crna Gora pod vladikama živi skoro samostalno u svojim planinama."""),
("ustanak", f"""[[K:20.7,44.1,7]][[Y:1804-02-15]][[M:20.58,44.33,ORAŠAC,1813-10-01]][[O:20.58,44.33,3.8]]Hiljadu osamsto četvrte u Orašcu počinje [[C:PRVI SRPSKI USTANAK|1804.]]Prvi srpski ustanak, pod vođstvom Karađorđa.
[[K:17.5,43.6,8]][[Y:1808-01-31]]Četiri godine kasnije Napoleon ukida Dubrovačku republiku, [[Y:1809-10-15]]a hiljadu osamsto devete od Dalmacije, Istre i dela Hrvatske
pravi [[C:ILIRSKE PROVINCIJE|NAPOLEON · 1809.]]Ilirske provincije. [[K:27.5,46.3,10]][[Y:1812-07-06]]Hiljadu osamsto dvanaeste Rusija od Turaka uzima [[C:BESARABIJA|RUSIJA · 1812.]]Besarabiju.
[[K:20.7,44.1,7]][[Y:1813-10-01]][[O:20.58,44.33,2.6]]Prvi ustanak je ugušen hiljadu osamsto trinaeste, ali već dve godine kasnije Miloš Obrenović [[M:20.42,43.95,TAKOVO,1833-01-01]]diže
[[Y:1815-04-23]][[O:20.42,43.95,3.4]][[C:DRUGI SRPSKI USTANAK|1815.]]Drugi srpski ustanak. {FULL}[[Y:1815-06-10]]Iste godine, posle pada Napoleona, Bečki kongres daje Habzburzima Dalmaciju, [[H:hbk,16.4,43.5]]Dubrovnik i ceo severni Jadran."""),
("grcka", f"""[[K:22.8,38.6,9]][[Y:1821-03-25]][[O:22.11,38.03,3.2]]Hiljadu osamsto dvadeset prve Grci dižu ustanak protiv Turaka. Rat traje skoro deset godina, [[Y:1827-10-20]][[M:21.67,36.93,NAVARIN,1830-01-01]][[A:#ffffff|18.8,37.6;21.5,36.95]]a u pomoć im dolaze Britanija,
[[A:#ffffff|19.2,36.2;21.45,36.85]]Francuska i [[A:#ffffff|24.5,37.0;21.85,36.95]]Rusija. [[Y:1830-02-03]]Hiljadu osamsto tridesete [[C:GRČKA|PRVA NEZAVISNA DRŽAVA BALKANA]][[H:gr]]Grčka postaje prva potpuno nezavisna država na Balkanu, [[Y:1832-05-08]]a dve godine kasnije dobija i svoje granice.
[[K:21.0,43.9,7]][[Y:1832-12-01]]U isto vreme Srbija je već kneževina sa svojim knezom, [[Y:1833-01-02]]a hiljadu osamsto trideset treće dobija [[C:KNEŽEVINA SRBIJA|1833.]]šest nahija,
i granice na Drini i Timoku."""),
("sredina", f"""{FULL}[[Y:1848-03-15]]Hiljadu osamsto četrdeset osme revolucija trese celu Evropu. [[K:20.8,45.3,6]][[Y:1849-11-19]]Posle nje, Beč Srbima u Ugarskoj daje [[C:VOJVODSTVO SRBIJA|I TAMIŠKI BANAT · 1849.]]Vojvodstvo Srbiju i Tamiški Banat,
ali ono traje samo jedanaest godina. [[K:25.8,45.6,10]][[Y:1859-02-06]]Hiljadu osamsto pedeset devete Vlaška i Moldavija biraju istog kneza, i tako nastaje [[C:RUMUNIJA|1859.]]Rumunija.
[[K:20.6,38.9,7]][[Y:1864-05-29]]Hiljadu osamsto šezdeset četvrte Britanci poklanjaju Grčkoj [[C:JONSKA OSTRVA|GRČKOJ · 1864.]]Jonska ostrva. [[K:21.0,44.0,7]][[Y:1867-04-19]]A hiljadu osamsto šezdeset sedme poslednji turski vojnici
napuštaju gradove Srbije, {FULL}[[Y:1867-05-30]]a Austrija se pretvara u [[C:AUSTROUGARSKA|1867.]]Austrougarsku."""),
("berlin", f"""[[K:18.2,43.3,6]][[Y:1875-07-01]][[M:18.17,43.23,NEVESINJE,1876-06-01]]Hiljadu osamsto sedamdeset pete u Hercegovini [[H:tr,18.17,43.23,#ff3b3b]]izbija ustanak, i Balkan opet gori. [[K:21.0,43.6,9]][[Y:1876-06-30]][[A:#d0213a|21.6,43.6;22.3,43.15]]Srbija i [[A:#b48be0|19.2,42.75;18.6,43.15]]Crna Gora ulaze u rat sa Turskom,
[[Y:1877-04-24]]a za njima i [[A:#ffffff|27.8,45.6;25.5,43.4]]Rusija. {FULL}[[Y:1878-07-14]]Posle ruske pobede, hiljadu osamsto sedamdeset osme, [[C:BERLINSKI KONGRES|1878.]]Berlinski kongres crta potpuno novu mapu.
[[H:rs0]]Srbija, [[H:me1]]Crna Gora i [[H:ro]]Rumunija postaju potpuno nezavisne. [[K:21.8,43.3,5]]Srbija dobija Niš, Pirot, Toplicu i Vranje. [[K:25.0,42.6,8]]Nastaje [[C:KNEŽEVINA BUGARSKA|1878.]]Kneževina Bugarska,
[[K:18.0,44.0,6]]a Austrougarska [[C:BOSNA I HERCEGOVINA|OKUPACIJA · 1878.]]okupira Bosnu i Hercegovinu."""),
("kraj19", f"""[[K:22.3,39.6,6]][[Y:1881-07-03]]Hiljadu osamsto osamdeset prve Grčka dobija [[C:TESALIJA|GRČKOJ · 1881.]]Tesaliju. [[K:21.0,43.6,7]][[Y:1882-03-07]]Godinu dana kasnije Srbija postaje [[C:KRALJEVINA SRBIJA|1882.]]kraljevina.
[[K:24.8,42.6,8]][[Y:1885-09-19]]Hiljadu osamsto osamdeset pete Bugarska se ujedinjuje sa Istočnom Rumelijom. [[Y:1885-11-14]][[A:#d0213a|21.9,43.3;22.95,42.8]]Srbija joj objavljuje rat, ali brzo [[M:23.04,42.85,SLIVNICA,1886-06-01]][[A:#a5cf4a|23.05,42.75;22.35,43.15]]gubi kod Slivnice.
[[K:24.9,35.3,6]][[Y:1898-12-01]]Hiljadu osamsto devedeset osme Krit [[H:kr]]dobija autonomiju pod turskom vlašću. {FULL}[[Y:1908-10-07]]A hiljadu devetsto osme stižu dva šoka odjednom:
[[C:BUGARSKA|NEZAVISNA · 1908.]]Bugarska proglašava punu nezavisnost, [[K:18.0,44.0,7]]a Austrougarska [[C:ANEKSIJA BIH|1908.]]anektira Bosnu i Hercegovinu."""),
("balkanski", f"""[[K:21.8,41.8,10]][[Y:1912-10-08]]Hiljadu devetsto dvanaeste Crna Gora, Srbija, Bugarska i Grčka zajedno [[A:#b48be0|19.26,42.44;19.51,42.07]][[A:#d0213a|21.9,43.3;21.43,42.0]]napadaju [[A:#a5cf4a|25.6,42.4;26.56,41.68]][[A:#3fa9f5|22.4,39.65;22.94,40.64]][[C:PRVI BALKANSKI RAT|1912.]]Osmansko carstvo.
[[K:19.8,41.0,6]][[Y:1912-11-29]]U Valoni se proglašava nezavisna [[C:ALBANIJA|1912.]]Albanija. [[K:22.5,41.5,12]]Za samo nekoliko meseci Turci gube skoro ceo Balkan, [[Y:1913-05-31]]a mirom u Londonu ostaje im samo
mali deo oko Istanbula. [[Y:1913-06-29]]Ali pobednici se svađaju oko Makedonije, i Bugarska [[A:#a5cf4a|23.3,42.05;22.35,41.95]]napada svoje [[A:#a5cf4a|23.6,41.45;22.95,40.9]]saveznike. [[Y:1913-08-11]][[A:#d0213a|21.8,42.2;22.8,42.05]][[A:#3fa9f5|22.95,40.9;23.65,41.35]][[A:#ff8f2e|26.1,44.4;25.6,43.3]][[C:DRUGI BALKANSKI RAT|1913.]]Gubi za mesec dana.
[[K:21.2,42.4,7]]Srbija dobija Kosovo i Vardarsku Makedoniju, [[K:23.5,38.8,9]]Grčka Solun i Krit, [[K:27.5,44.0,6]]a Rumunija južnu Dobrudžu. [[K:20.0,43.0,6]]Srbija i Crna Gora sada imaju zajedničku granicu."""),
("prvi", f"""[[K:18.4,43.86,5]][[Y:1914-06-28]][[M:18.413,43.858,SARAJEVO,1914-10-01]]Hiljadu devetsto četrnaeste u Sarajevu je [[H:hbk,18.41,43.86,#ff3b3b]]ubijen nadvojvoda Franc Ferdinand, i počinje [[C:PRVI SVETSKI RAT|1914.]]Prvi svetski rat.
[[K:20.5,43.0,9]][[Y:1915-12-01]]Do kraja sledeće godine Srbija i Crna Gora su okupirane, a srpska vojska se [[A:~#ffffff|20.9,43.95;20.69,43.72;20.29,42.66;19.5,42.07;19.45,41.32;19.92,39.62]][[M:19.92,39.62,KRF,1916-09-01]]povlači preko Albanije. {FULL}[[Y:1918-10-30]]Ali hiljadu devetsto osamnaeste
[[C:AUSTROUGARSKA|RASPAD · 1918.]]Austrougarska se raspada. [[K:18.5,44.0,11]][[Y:1918-12-02]]Prvog decembra u Beogradu nastaje [[C:KRALJEVSTVO SHS|1. DECEMBAR 1918.]]Kraljevstvo Srba, Hrvata i Slovenaca.
{FULL}[[Y:1920-06-05]]Mirovni ugovori posle rata crtaju nove granice: [[K:25.0,46.5,11]]Rumunija dobija Transilvaniju i Besarabiju, [[K:19.5,47.0,8]]a Mađarska gubi dve trećine svoje teritorije."""),
("izmedju", f"""{FULL}[[Y:1923-10-29]]Hiljadu devetsto dvadeset treće Osmansko carstvo i zvanično nestaje, a na njegovom mestu nastaje [[C:TURSKA|REPUBLIKA · 1923.]][[H:tr,32.85,39.93]]Republika Turska.
[[K:14.6,45.2,4]][[Y:1924-02-23]]Godinu kasnije Rijeka pripada Italiji. [[K:18.5,44.0,11]][[Y:1929-10-04]]Hiljadu devetsto dvadeset devete kralj Aleksandar menja ime države u [[C:KRALJEVINA JUGOSLAVIJA|1929.]]Kraljevina Jugoslavija.
[[K:20.0,41.0,6]][[Y:1939-04-12]][[A:#3aa655|17.6,40.8;19.45,41.32]]Deset godina kasnije Italija okupira Albaniju, [[K:25.5,45.8,11]][[Y:1940-06-29]]a hiljadu devetsto četrdesete Rumunija mora da preda Besarabiju Sovjetima,
[[Y:1940-08-31]]severnu Transilvaniju Mađarskoj, [[Y:1940-09-08]]a južnu Dobrudžu Bugarskoj."""),
("drugi", f"""{FULL}[[Y:1941-04-06]]Šestog aprila hiljadu devetsto četrdeset prve Nemačka i saveznici [[A:#9e9e9e|15.6,46.7;16.3,45.85]][[A:#9e9e9e|19.0,46.5;20.1,45.3]]napadaju [[A:#9e9e9e|22.9,42.75;21.95,43.3]][[A:#9e9e9e|23.2,41.7;22.95,40.7]][[C:APRILSKI RAT|1941.]]Jugoslaviju i Grčku. [[Y:1941-04-18]]Jugoslavija pada za samo jedanaest dana
i nestaje sa mape. [[K:18.6,44.0,11]][[Y:1941-05-01]]Nastaje [[H:ndh]]Nezavisna Država Hrvatska, [[H:rs0]]Srbija je pod nemačkom vojnom upravom, a ostatak dele [[H:it]]Italija, [[H:hu]]Mađarska, [[H:bg]]Bugarska i [[H:al]]Albanija
pod italijanskom vlašću. [[K:22.5,39.0,9]]Grčku dele [[H:gr]]Nemci, Italijani i [[H:bg]]Bugari. {FULL}[[Y:1943-09-10]]Hiljadu devetsto četrdeset treće Italija kapitulira, a njene delove preuzimaju Nemci.
[[K:18.5,44.0,11]][[Y:1945-05-16]]Do maja hiljadu devetsto četrdeset pete rat je gotov, i [[C:JUGOSLAVIJA|1945.]][[H:yu2]]Jugoslavija se vraća na mapu, sada kao federacija šest republika."""),
("hladni", f"""[[K:14.3,45.3,4]][[Y:1947-02-11]]Hiljadu devetsto četrdeset sedme Italija predaje Jugoslaviji Istru, Zadar i ostrva, [[K:27.0,36.6,5]]a Grčkoj [[C:DODEKANEZ|GRČKOJ · 1947.]]Dodekanez.
[[K:13.8,45.6,3.5]]Trst postaje [[C:SLOBODNA TERITORIJA TRST|1947.]]slobodna teritorija pod upravom saveznika. [[Y:1954-10-06]]Hiljadu devetsto pedeset četvrte i on se deli: grad pripada [[H:it,13.77,45.65]]Italiji, a zaleđe [[H:yu2,13.9,45.5]]Jugoslaviji.
{FULL}[[Y:1955-01-01]]A onda, nešto što se na Balkanu ranije nije desilo. [[C:37 GODINA|BEZ PROMENE GRANICA]]Trideset sedam godina nijedna granica se nije pomerila.
Godine prolaze, vlade se menjaju, ali mapa stoji. [[S:1980-05-04]]Hiljadu devetsto osamdesete umire Tito. [[Y:1990-12-01]]A deset godina kasnije zemlja počinje da puca po šavovima."""),
("raspad", f"""[[K:16.5,45.5,7]][[Y:1991-06-25]]Dvadeset petog juna hiljadu devetsto devedeset prve [[C:SLOVENIJA I HRVATSKA|NEZAVISNOST · 1991.]]Slovenija i Hrvatska proglašavaju nezavisnost. [[K:28.5,47.0,7]][[Y:1991-08-27]]Krajem avgusta
i Moldavija se odvaja od Sovjetskog Saveza. [[K:21.7,41.6,5]][[Y:1991-09-09]]U septembru [[C:MAKEDONIJA|1991.]]Makedonija bira nezavisnost na referendumu. [[K:17.8,44.2,5]][[Y:1992-03-04]]Hiljadu devetsto devedeset druge
nezavisnost proglašava [[C:BOSNA I HERCEGOVINA|1992.]]Bosna i Hercegovina, [[K:20.5,43.5,8]][[Y:1992-04-28]]a Srbija i Crna Gora prave [[C:SR JUGOSLAVIJA|1992.]]Saveznu Republiku Jugoslaviju. Počinju ratovi koji traju do kraja decenije."""),
("danas", f"""[[K:20.5,43.5,8]][[Y:2003-02-05]]Dve hiljade treće, Jugoslavija i zvanično nestaje. Ostaje [[C:SRBIJA I CRNA GORA|2003.]][[H:srj]]državna zajednica Srbija i Crna Gora. [[K:19.3,42.8,4]][[Y:2006-06-06]]Dve hiljade šeste
[[C:CRNA GORA|NEZAVISNA · 2006.]]Crna Gora na referendumu bira nezavisnost, i posle osamdeset osam godina Srbija je [[H:rs,20.46,44.82]]opet sama. [[K:20.9,42.6,4]][[Y:2008-02-18]]Dve hiljade osme skupština Kosova jednostrano
proglašava nezavisnost, koju [[H:rs,20.46,44.82]]Srbija ne priznaje. [[K:21.7,41.6,5]][[Y:2019-02-13]]Dve hiljade devetnaeste Makedonija menja ime u [[C:SEVERNA MAKEDONIJA|2019.]][[H:mk]]Severna Makedonija. {FULL}[[Y:2025-06-01]]I to je mapa danas."""),
("outro", f"""{FULL}[[D:1800-06-01]]Za dvesta dvadeset pet godina na ovom komadu Evrope nestala su dva carstva, rodila se i raspala jedna velika država,
a nastalo je više od deset novih. [[S:2025-06-01]]Granice koje danas izgledaju večne, mlađe su od jednog ljudskog života. [[K:21.5,43.2,17]]Koja promena vas je najviše iznenadila?
[[H:*]]Pišite u komentarima, i zapratite [[C:GEO BALKAN|ZAPRATI]]Geo Balkan za još ovakvih priča."""),
]
# slike: (deo, reč, koja po redu, oznaka) -> [[F:slika|NASLOV|podnaslov|B=velika]] ispred te reči
import re
FOT = [("ustanak", "Orašcu", 1, "karadjordje_0|ORAŠAC, 1804.|Prvi srpski ustanak|"), ("ustanak", "Karađorđa.", 1, "karadjordje_1|KARAĐORĐE|vođa ustanka|"),
       ("ustanak", "Dubrovačku", 1, "dubrovnik_0|DUBROVNIK|kraj republike · 1808.|"), ("ustanak", "Ilirske", 1, "ilirske_0|NAPOLEON|Ilirske provincije · 1809.|"),
       ("ustanak", "Miloš", 1, "milos_1|MILOŠ OBRENOVIĆ|vođa drugog ustanka|"), ("ustanak", "Drugi", 1, "milos_0|TAKOVO, 1815.|Drugi srpski ustanak|"),
       ("ustanak", "Bečki", 1, "bec_0|BEČKI KONGRES|1815.|"),
       ("grcka", "Grci", 1, "grcka_0|ALEKSANDAR IPSILANTI|grčki ustanak · 1821.|"), ("grcka", "Britanija,", 1, "grcka_1|LORD BAJRON U MESOLONGIJU|1824.|"),
       ("grcka", "kasnije", 1, "grcka30_0|KRALJ OTON|prvi kralj Grčke · 1832.|"),
       ("sredina", "revolucija", 1, "1848_0|MAJSKA SKUPŠTINA|Sremski Karlovci · 1848.|"), ("sredina", "Vlaška", 1, "rumunija_0|UJEDINJENJE|Vlaška i Moldavija · 1859.|"),
       ("sredina", "Rumunija.", 1, "rumunija_1|ALEKSANDAR JOAN KUZA|prvi knez Rumunije|"), ("sredina", "Jonska", 1, "jonska_0|JONSKA OSTRVA|uz Grčku · 1864.|"),
       ("sredina", "poslednji", 1, "1867_0|KNEZ MIHAILO|gradovi predati · 1867.|"),
       ("berlin", "izbija", 1, "hercegovina_0|HERCEGOVAČKI USTANAK|1875.|"), ("berlin", "Srbija", 1, "hercegovina_1|RAT SA TURSKOM|1876.|"),
       ("berlin", "Rusija.", 1, "rusturski_0|ŠIPKA|rusko-turski rat · 1877.|"), ("berlin", "pobede,", 1, "berlin_0|BERLINSKI KONGRES|13. jul 1878.|B"),
       ("kraj19", "kraljevina.", 1, "kraljevina_0|KRALJ MILAN|Kraljevina Srbija · 1882.|"), ("kraj19", "ujedinjuje", 1, "slivnica_0|UJEDINJENJE BUGARSKE|1885.|"),
       ("kraj19", "Krit", 1, "krit_0|KRIT|autonomija · 1898.|"), ("kraj19", "šoka", 1, "1908_0|ANEKSIONA KRIZA|1908.|"),
       ("balkanski", "zajedno", 1, "balkanski1_1|NA NOŽ!|Prvi balkanski rat · 1912.|"), ("balkanski", "gube", 1, "balkanski1_0|ULAZAK U SOLUN|1912.|"),
       ("balkanski", "svađaju", 1, "balkanski2_0|DRUGI BALKANSKI RAT|1913.|"), ("balkanski", "Srbija", 2, "balkanski2_1|MIR U BUKUREŠTU|avgust 1913.|"),
       ("prvi", "ubijen", 1, "sarajevo_0|ATENTAT U SARAJEVU|28. jun 1914.|B"), ("prvi", "povlači", 1, "povlacenje_0|POVLAČENJE PREKO ALBANIJE|1915.|"),
       ("prvi", "Albanije.", 1, "povlacenje_1|ALBANSKA GOLGOTA|zima 1915.|"), ("prvi", "Beogradu", 1, "1918_1|PROGLAŠENJE KRALJEVSTVA|1. decembar 1918.|"),
       ("prvi", "Mirovni", 1, "1918_0|NIKOLA PAŠIĆ|mirovna konferencija · 1919.|"),
       ("izmedju", "Osmansko", 1, "turska_0|ATATURK|Republika Turska · 1923.|"), ("izmedju", "Rijeka", 1, "rijeka_0|RIJEKA|uz Italiju · 1924.|"),
       ("izmedju", "Aleksandar", 1, "aleksandar_0|KRALJ ALEKSANDAR|1929.|"), ("izmedju", "okupira", 1, "albanija39_0|ITALIJA U ALBANIJI|1939.|"),
       ("izmedju", "Besarabiju", 1, "1940_0|BESARABIJA|Sovjeti · 1940.|"),
       ("drugi", "pada", 1, "aprilski_0|APRILSKI RAT|1941.|"), ("drugi", "kapitulira,", 1, "1943_0|KAPITULACIJA ITALIJE|1943.|"),
       ("drugi", "gotov,", 1, "1945_0|OSLOBOĐENJE|1945.|"), ("drugi", "federacija", 1, "1945_1|JOSIP BROZ TITO|FNR Jugoslavija|"),
       ("hladni", "Hiljadu", 1, "trst_1|MIROVNA KONFERENCIJA|Pariz · 1946–1947.|"), ("hladni", "Trst", 1, "trst_0|GRANICA KOD TRSTA|slobodna teritorija · 1947.|"),
       ("hladni", "Tito.", 1, "tito80_0|SAHRANA TITA|maj 1980.|B"),
       ("raspad", "proglašavaju", 1, "1991_0|RAT U SLOVENIJI|1991.|"), ("raspad", "Počinju", 1, "1991_1|VUKOVAR|1991.|"),
       ("raspad", "traju", 1, "makedonija_0|SARAJEVO|opsada · 1992–1995.|"),
       ("danas", "referendumu", 1, "2006_0|CRNA GORA|referendum · 2006.|"), ("danas", "menja", 1, "2019_0|PRESPANSKI SPORAZUM|2018.|")]
def _ins(src, w, n, mk):
    parts = re.split(r"(\[\[.*?\]\]|\s+)", src); c = 0
    for i, p in enumerate(parts):
        if p == w:
            c += 1
            if c == n: parts[i] = f"[[F:{mk}]]" + p; return "".join(parts)
    raise SystemExit(f"nema reči {w} #{n}")
P = [(k, t) for k, t in P]
for k_, w_, n_, mk_ in FOT:
    j = next(i for i, (k, t) in enumerate(P) if k == k_); P[j] = (k_, _ins(" ".join(P[j][1].split()), w_, n_, mk_))
json.dump({"naslov": "Granice Balkana kroz svaku godinu, 1800 → danas", "delovi": [{"id": k, "src": " ".join(t.split())} for k, t in P]}, open("sadrzaj.json", "w"), ensure_ascii=False, indent=1)
import re
n = sum(len(re.sub(r"\[\[.*?\]\]", " ", t).split()) for _, t in P); print("reči", n, "≈", round(n / 2.3 / 60, 1), "min")
