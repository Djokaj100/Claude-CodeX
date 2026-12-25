# Scenario: tekst naracije sa oznakama [[Y:datum]] (brojač godina stiže do datuma na sledećoj reči), [[D:datum]] (skok),
# [[K:lon,lat,širina°]] (kamera), [[C:NASLOV|podnaslov]] (kartica), [[M:lon,lat,natpis,do]] (pulsirajuća tačka do datuma)
import json
FULL = "[[K:21.5,43.2,21]]"
P = [
("hook", f"""[[D:1800-06-01]]{FULL}Ovo je Balkan hiljadu osamsto [[Y:1800-06-01]]godine. Ovo je Balkan [[Y:2025-06-01]]danas. Između ove dve mape nestala su dva carstva,
rodilo se više od deset država, a granice su se pomerale skoro svake decenije. [[D:1800-06-01]][[C:GRANICE BALKANA|1800 → DANAS]]Pratićemo svaku godinu, od hiljadu osamsto do danas."""),
("p1800", f"""[[Y:1800-06-02]]Hiljadu osamsto. Skoro ceo Balkan je u rukama [[C:OSMANSKO CARSTVO|1800.]]Osmanskog carstva, od Bosne do Grčke.
Severno od Save i Dunava vlada [[C:HABZBURŠKA MONARHIJA|BEČ]]Habzburška monarhija. Na jadranskoj obali [[K:18.1,42.75,6]]još postoji slobodna [[C:DUBROVAČKA REPUBLIKA|SLOBODNA]]Dubrovačka republika,
[[K:19.3,42.6,6]]a Crna Gora pod vladikama živi skoro samostalno u svojim planinama."""),
("ustanak", f"""[[K:20.7,44.1,7]][[Y:1804-02-15]][[M:20.58,44.33,ORAŠAC,1813-10-01]]Hiljadu osamsto četvrte u Orašcu počinje [[C:PRVI SRPSKI USTANAK|1804.]]Prvi srpski ustanak, pod vođstvom Karađorđa.
[[K:17.5,43.6,8]][[Y:1808-01-31]]Četiri godine kasnije Napoleon ukida Dubrovačku republiku, [[Y:1809-10-15]]a hiljadu osamsto devete od Dalmacije, Istre i dela Hrvatske
pravi [[C:ILIRSKE PROVINCIJE|NAPOLEON · 1809.]]Ilirske provincije. [[K:27.5,46.3,10]][[Y:1812-07-06]]Hiljadu osamsto dvanaeste Rusija od Turaka uzima [[C:BESARABIJA|RUSIJA · 1812.]]Besarabiju.
[[K:20.7,44.1,7]][[Y:1813-10-01]]Prvi ustanak je ugušen hiljadu osamsto trinaeste, [[Y:1815-04-23]][[M:20.42,43.95,TAKOVO,1833-01-01]]ali već dve godine kasnije Miloš Obrenović diže
[[C:DRUGI SRPSKI USTANAK|1815.]]Drugi srpski ustanak. {FULL}[[Y:1815-06-10]]Iste godine, posle pada Napoleona, Bečki kongres daje Habzburzima Dalmaciju, Dubrovnik i ceo severni Jadran."""),
("grcka", f"""[[K:22.8,38.6,9]][[Y:1821-03-25]]Hiljadu osamsto dvadeset prve Grci dižu ustanak protiv Turaka. Rat traje skoro deset godina, [[Y:1827-10-20]]a u pomoć im dolaze Britanija,
Francuska i Rusija. [[Y:1830-02-03]]Hiljadu osamsto tridesete [[C:GRČKA|PRVA NEZAVISNA DRŽAVA BALKANA]]Grčka postaje prva potpuno nezavisna država na Balkanu, [[Y:1832-05-08]]a dve godine kasnije dobija i svoje granice.
[[K:21.0,43.9,7]][[Y:1832-12-01]]U isto vreme Srbija je već kneževina sa svojim knezom, [[Y:1833-01-02]]a hiljadu osamsto trideset treće dobija [[C:KNEŽEVINA SRBIJA|1833.]]šest nahija,
i granice na Drini i Timoku."""),
("sredina", f"""{FULL}[[Y:1848-03-15]]Hiljadu osamsto četrdeset osme revolucija trese celu Evropu. [[K:20.8,45.3,6]][[Y:1849-11-19]]Posle nje, Beč Srbima u Ugarskoj daje [[C:VOJVODSTVO SRBIJA|I TAMIŠKI BANAT · 1849.]]Vojvodstvo Srbiju i Tamiški Banat,
ali ono traje samo jedanaest godina. [[K:25.8,45.6,10]][[Y:1859-02-06]]Hiljadu osamsto pedeset devete Vlaška i Moldavija biraju istog kneza, i tako nastaje [[C:RUMUNIJA|1859.]]Rumunija.
[[K:20.6,38.9,7]][[Y:1864-05-29]]Hiljadu osamsto šezdeset četvrte Britanci poklanjaju Grčkoj [[C:JONSKA OSTRVA|GRČKOJ · 1864.]]Jonska ostrva. [[K:21.0,44.0,7]][[Y:1867-04-19]]A hiljadu osamsto šezdeset sedme poslednji turski vojnici
napuštaju gradove Srbije, {FULL}[[Y:1867-05-30]]a Austrija se pretvara u [[C:AUSTROUGARSKA|1867.]]Austrougarsku."""),
("berlin", f"""[[K:18.2,43.3,6]][[Y:1875-07-01]]Hiljadu osamsto sedamdeset pete u Hercegovini izbija ustanak, i Balkan opet gori. [[K:21.0,43.6,9]][[Y:1876-06-30]]Srbija i Crna Gora ulaze u rat sa Turskom,
[[Y:1877-04-24]]a za njima i Rusija. {FULL}[[Y:1878-07-14]]Posle ruske pobede, hiljadu osamsto sedamdeset osme, [[C:BERLINSKI KONGRES|1878.]]Berlinski kongres crta potpuno novu mapu.
Srbija, Crna Gora i Rumunija postaju potpuno nezavisne. [[K:21.8,43.3,5]]Srbija dobija Niš, Pirot, Toplicu i Vranje. [[K:25.0,42.6,8]]Nastaje [[C:KNEŽEVINA BUGARSKA|1878.]]Kneževina Bugarska,
[[K:18.0,44.0,6]]a Austrougarska [[C:BOSNA I HERCEGOVINA|OKUPACIJA · 1878.]]okupira Bosnu i Hercegovinu."""),
("kraj19", f"""[[K:22.3,39.6,6]][[Y:1881-07-03]]Hiljadu osamsto osamdeset prve Grčka dobija [[C:TESALIJA|GRČKOJ · 1881.]]Tesaliju. [[K:21.0,43.6,7]][[Y:1882-03-07]]Godinu dana kasnije Srbija postaje [[C:KRALJEVINA SRBIJA|1882.]]kraljevina.
[[K:24.8,42.6,8]][[Y:1885-09-19]]Hiljadu osamsto osamdeset pete Bugarska se ujedinjuje sa Istočnom Rumelijom. [[Y:1885-11-14]]Srbija joj objavljuje rat, ali brzo gubi kod Slivnice.
[[K:24.9,35.3,6]][[Y:1898-12-01]]Hiljadu osamsto devedeset osme Krit dobija autonomiju pod turskom vlašću. {FULL}[[Y:1908-10-07]]A hiljadu devetsto osme stižu dva šoka odjednom:
[[C:BUGARSKA|NEZAVISNA · 1908.]]Bugarska proglašava punu nezavisnost, [[K:18.0,44.0,7]]a Austrougarska [[C:ANEKSIJA BIH|1908.]]anektira Bosnu i Hercegovinu."""),
("balkanski", f"""[[K:21.8,41.8,10]][[Y:1912-10-08]]Hiljadu devetsto dvanaeste Crna Gora, Srbija, Bugarska i Grčka zajedno napadaju [[C:PRVI BALKANSKI RAT|1912.]]Osmansko carstvo.
[[K:19.8,41.0,6]][[Y:1912-11-29]]U Valoni se proglašava nezavisna [[C:ALBANIJA|1912.]]Albanija. [[K:22.5,41.5,12]]Za samo nekoliko meseci Turci gube skoro ceo Balkan, [[Y:1913-05-31]]a mirom u Londonu ostaje im samo
mali deo oko Istanbula. [[Y:1913-06-29]]Ali pobednici se svađaju oko Makedonije, i Bugarska napada svoje saveznike. [[Y:1913-08-11]][[C:DRUGI BALKANSKI RAT|1913.]]Gubi za mesec dana.
[[K:21.2,42.4,7]]Srbija dobija Kosovo i Vardarsku Makedoniju, [[K:23.5,38.8,9]]Grčka Solun i Krit, [[K:27.5,44.0,6]]a Rumunija južnu Dobrudžu. [[K:20.0,43.0,6]]Srbija i Crna Gora sada imaju zajedničku granicu."""),
("prvi", f"""[[K:18.4,43.86,5]][[Y:1914-06-28]][[M:18.413,43.858,SARAJEVO,1914-10-01]]Hiljadu devetsto četrnaeste u Sarajevu je ubijen nadvojvoda Franc Ferdinand, i počinje [[C:PRVI SVETSKI RAT|1914.]]Prvi svetski rat.
[[K:20.5,43.0,9]][[Y:1915-12-01]]Do kraja sledeće godine Srbija i Crna Gora su okupirane, a srpska vojska se povlači preko Albanije. {FULL}[[Y:1918-10-30]]Ali hiljadu devetsto osamnaeste
[[C:AUSTROUGARSKA|RASPAD · 1918.]]Austrougarska se raspada. [[K:18.5,44.0,11]][[Y:1918-12-02]]Prvog decembra u Beogradu nastaje [[C:KRALJEVSTVO SHS|1. DECEMBAR 1918.]]Kraljevstvo Srba, Hrvata i Slovenaca.
{FULL}[[Y:1920-06-05]]Mirovni ugovori posle rata crtaju nove granice: [[K:25.0,46.5,11]]Rumunija dobija Transilvaniju i Besarabiju, [[K:19.5,47.0,8]]a Mađarska gubi dve trećine svoje teritorije."""),
("izmedju", f"""{FULL}[[Y:1923-10-29]]Hiljadu devetsto dvadeset treće Osmansko carstvo i zvanično nestaje, a na njegovom mestu nastaje [[C:TURSKA|REPUBLIKA · 1923.]]Republika Turska.
[[K:14.6,45.2,4]][[Y:1924-02-23]]Godinu kasnije Rijeka pripada Italiji. [[K:18.5,44.0,11]][[Y:1929-10-04]]Hiljadu devetsto dvadeset devete kralj Aleksandar menja ime države u [[C:KRALJEVINA JUGOSLAVIJA|1929.]]Kraljevina Jugoslavija.
[[K:20.0,41.0,6]][[Y:1939-04-12]]Deset godina kasnije Italija okupira Albaniju, [[K:25.5,45.8,11]][[Y:1940-06-29]]a hiljadu devetsto četrdesete Rumunija mora da preda Besarabiju Sovjetima,
[[Y:1940-08-31]]severnu Transilvaniju Mađarskoj, [[Y:1940-09-08]]a južnu Dobrudžu Bugarskoj."""),
("drugi", f"""{FULL}[[Y:1941-04-06]]Šestog aprila hiljadu devetsto četrdeset prve Nemačka i saveznici napadaju [[C:APRILSKI RAT|1941.]]Jugoslaviju i Grčku. [[Y:1941-04-18]]Jugoslavija pada za samo jedanaest dana
i nestaje sa mape. [[K:18.6,44.0,11]][[Y:1941-05-01]]Nastaje Nezavisna Država Hrvatska, Srbija je pod nemačkom vojnom upravom, a ostatak dele Italija, Mađarska, Bugarska i Albanija
pod italijanskom vlašću. [[K:22.5,39.0,9]]Grčku dele Nemci, Italijani i Bugari. {FULL}[[Y:1943-09-10]]Hiljadu devetsto četrdeset treće Italija kapitulira, a njene delove preuzimaju Nemci.
[[K:18.5,44.0,11]][[Y:1945-05-16]]Do maja hiljadu devetsto četrdeset pete rat je gotov, i [[C:JUGOSLAVIJA|1945.]]Jugoslavija se vraća na mapu, sada kao federacija šest republika."""),
("hladni", f"""[[K:14.3,45.3,4]][[Y:1947-02-11]]Hiljadu devetsto četrdeset sedme Italija predaje Jugoslaviji Istru, Zadar i ostrva, [[K:27.0,36.6,5]]a Grčkoj [[C:DODEKANEZ|GRČKOJ · 1947.]]Dodekanez.
[[K:13.8,45.6,3.5]]Trst postaje [[C:SLOBODNA TERITORIJA TRST|1947.]]slobodna teritorija pod upravom saveznika. [[Y:1954-10-06]]Hiljadu devetsto pedeset četvrte i on se deli: grad pripada Italiji, a zaleđe Jugoslaviji.
{FULL}[[Y:1955-01-01]]A onda, nešto što se na Balkanu ranije nije desilo. [[C:37 GODINA|BEZ PROMENE GRANICA]]Trideset sedam godina nijedna granica se nije pomerila.
Godine prolaze, vlade se menjaju, ali mapa stoji. [[S:1980-05-04]]Hiljadu devetsto osamdesete umire Tito. [[Y:1990-12-01]]A deset godina kasnije zemlja počinje da puca po šavovima."""),
("raspad", f"""[[K:16.5,45.5,7]][[Y:1991-06-25]]Dvadeset petog juna hiljadu devetsto devedeset prve [[C:SLOVENIJA I HRVATSKA|NEZAVISNOST · 1991.]]Slovenija i Hrvatska proglašavaju nezavisnost. [[K:28.5,47.0,7]][[Y:1991-08-27]]Krajem avgusta
i Moldavija se odvaja od Sovjetskog Saveza. [[K:21.7,41.6,5]][[Y:1991-09-09]]U septembru [[C:MAKEDONIJA|1991.]]Makedonija bira nezavisnost na referendumu. [[K:17.8,44.2,5]][[Y:1992-03-04]]Hiljadu devetsto devedeset druge
nezavisnost proglašava [[C:BOSNA I HERCEGOVINA|1992.]]Bosna i Hercegovina, [[K:20.5,43.5,8]][[Y:1992-04-28]]a Srbija i Crna Gora prave [[C:SR JUGOSLAVIJA|1992.]]Saveznu Republiku Jugoslaviju. Počinju ratovi koji traju do kraja decenije."""),
("danas", f"""[[K:20.5,43.5,8]][[Y:2003-02-05]]Dve hiljade treće, Jugoslavija i zvanično nestaje. Ostaje [[C:SRBIJA I CRNA GORA|2003.]]državna zajednica Srbija i Crna Gora. [[K:19.3,42.8,4]][[Y:2006-06-06]]Dve hiljade šeste
[[C:CRNA GORA|NEZAVISNA · 2006.]]Crna Gora na referendumu bira nezavisnost, i posle osamdeset osam godina Srbija je opet sama. [[K:20.9,42.6,4]][[Y:2008-02-18]]Dve hiljade osme skupština Kosova jednostrano
proglašava nezavisnost, koju Srbija ne priznaje. [[K:21.7,41.6,5]][[Y:2019-02-13]]Dve hiljade devetnaeste Makedonija menja ime u [[C:SEVERNA MAKEDONIJA|2019.]]Severna Makedonija. {FULL}[[Y:2025-06-01]]I to je mapa danas."""),
("outro", f"""{FULL}[[D:1800-06-01]]Za dvesta dvadeset pet godina na ovom komadu Evrope nestala su dva carstva, rodila se i raspala jedna velika država,
a nastalo je više od deset novih. [[S:2025-06-01]]Granice koje danas izgledaju večne, mlađe su od jednog ljudskog života. Koja promena vas je najviše iznenadila?
Pišite u komentarima, i zapratite [[C:GEO BALKAN|ZAPRATI]]Geo Balkan za još ovakvih priča."""),
]
json.dump({"naslov": "Granice Balkana kroz svaku godinu, 1800 → danas", "delovi": [{"id": k, "src": " ".join(t.split())} for k, t in P]}, open("sadrzaj.json", "w"), ensure_ascii=False, indent=1)
import re
n = sum(len(re.sub(r"\[\[.*?\]\]", " ", t).split()) for _, t in P); print("reči", n, "≈", round(n / 2.3 / 60, 1), "min")
