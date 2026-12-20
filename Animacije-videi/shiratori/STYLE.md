# STYLE.md: „Diorama dokumentarac" (pravila za svaki sledeći video)

Izvedeno iz ANALIZA.md. Format: **1920×1080, 30 fps** (original je vertikalan 720×1280; sve veličine
ispod su prevedene na pejzaž). Likovi, tekst i logo su uvek **naši**, a od originala uzimamo samo stil.

## 1. Paleta (hex)

| Uloga | Hex |
|---|---|
| Noć, nebo | `#1c2a55` → `#253564` (gradijent na gore svetlije) |
| Noć, sneg/tlo | `#3a4871` |
| Mesec / reflektor | `#e7e7e7`, oreol `#6f86c7` na 25 % |
| Drvo, svetlo | `#8a5a3c` |
| Drvo, srednje | `#533b31` |
| Drvo, tamno | `#3d2a26` |
| Pod ćelije | `#432f1f` |
| Zid ćelije, hladni | `#4a4547` |
| Bakar (Akita) | `#c97a4e` → `#e3a17a` |
| Metal (katanac, okovi) | `#21253e`, odsjaj `#4b5177` |
| Toplo svetlo lampe | `#ffcf7a` |
| Uniforma zatvorenika | `#d38147`, senka `#a85f30` |
| Koža | `#efc193`, senka `#d49d70` |
| Kosa / brada | `#1e1714` |
| Čuvar / policajac | `#1f2a44`, kapa `#151c30` |
| Lampion, akcent crveni | `#c0392b` |
| Titl, aktivna reč | `#ffffff` |
| Titl, ostale reči | `#ffffff` na 55 % |
| Okvir ključne reči | `#3a70d2` |
| Nalepnica, podloga | `#f4f4f4` |
| Nalepnica, tekst | `#5b2019` |
| Sepija „legenda" | grade: zasićenje 0.25, toniranje `#8a6a45` |

Pravilo: **svaka scena je ili hladna noć (plavo) ili topla unutrašnjost (smeđe/narandžasto)**.
Narandžasta uniforma je uvek najtoplija i najzasićenija stvar u kadru.

## 2. Fontovi i veličine (1920×1080)

| Element | Font | Veličina | Pozicija |
|---|---|---|---|
| Titl (reč po reč) | Nunito 800 | 64 px, razmak reči 16 px | gore, centar, vrh teksta na y = 110 |
| Nalepnica (godina, broj, činjenica) | Nunito 900, VERZAL | 40 px, podloga 22×44 px padding, radius 14 | iznad tla u kadru, obično y ≈ 760 |
| Kartica lokacije | Nunito 900 VERZAL + Nunito 700 | 34 px + 16 px | dole levo, x = 120, y = 860 |
| Oznaka THE LEGEND / THE FACTS | Nunito 900 VERZAL | 18 px, razmak slova 0.2 em | dole centar, y = 1010 |

- Titl grupe: 3–6 reči, jedna grupa na ekranu; nova grupa na kraju rečenice ili posle pauze ≥ 150 ms.
- Ključna reč (imenica koja nosi priču: mesto, godina, predmet) dobija plavi okvir.

## 3. Tempo

- **Naracija 200–240 reči u minuti**, pauze samo između delova priče (0,5–0,9 s).
- **Kadar 2–3,5 s** (prosek 3 s); udica (prvih 15 s) i vrhunac kraći, oko 1,5–2 s; završni kadar može 5–7 s.
- Rez pada **na reč** koja imenuje ono što je u sledećem kadru.

## 4. Kamera

- Nijedan kadar nije miran: **dolly-in 4–8 %** tokom kadra, ease `sine.inOut`; povremeno blago
  kruženje (±4°) ili spuštanje.
- Uglovi: ptičja perspektiva za mesta, simetrični hodnik u centralnoj perspektivi, nisko iznad poda u
  ćeliji, krupni plan predmeta (katanac, ruke, cigareta).
- Magla/vinjeta: tamna vinjeta 35 % na ivicama, boja magle = boja pozadine scene.

## 5. Likovi

- Niski poligoni: glava = zaobljena kocka, kapa kose, puna brada, ruke/noge kvadri. Ravno senčenje,
  bez kontura, mekana kontaktna senka.
- Pokreti mali: disanje (±1,5 % skale), okret glave. Akcija = rez na krupan plan šaka/stopala.

## 6. Prelazi

- Podrazumevano **tvrdi rez**.
- Promena godine/mesta: brzo utapanje 0,3 s.
- „Legenda" (nepotvrđeno): sepija grade + oznaka THE LEGEND; povratak u boju + THE FACTS.
- Poslednji kadar rimuje prvi.

## 7. Zvuk

- Glas: muški, američki, smiren ali brz (Kokoro `am_michael`, brzina 1.2).
- Muzika: tamni ambijentalni filmski bed **bez jakog ritma**, menja raspoloženje po činovima
  (napetost → bekstvo → nežno na kraju). Pod glasom na ~0.16 jačine; miks −14 LUFS, vrh ≤ −1 dBTP.
- Efekti, samo sa uzrokom na ekranu: whoosh na rezu na novo mesto (rotiraj 2–3 različita),
  pop na nalepnici, udar basa samo na vrhuncu (jednom), kratak riser pred vrhunac.
