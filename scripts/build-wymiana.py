import json, re, sys
S = {}
def step(k, name, say, responses, tip=None):
    d = {"name": name, "say": say}
    if tip: d["tip"] = tip
    d["responses"] = [{"label": l, "next": n} for l, n in responses]
    S[k] = d

step("start", "Powitanie",
 "Dzień dobry! Czy rozmawiam z Panią/Panem [IMIĘ]?",
 [("Tak", "intro"), ("Nie ma teraz / zajęty", "objection_czas"), ("Zły numer", "end_wrong_number")],
 "Uśmiech, spokojny ton. Czekaj na 'tak'.")

step("intro", "Przedstawienie",
 "[Twoje imię] z tej strony... (pauza 2 sekundy)\n\nDzwonię w sprawie Państwa zgłoszenia, zajmę dosłownie 2 minuty. Może być?",
 [("Tak / Słucham", "hook"), ("Nie mam czasu", "objection_czas"), ("Nie zgłaszałem się", "objection_nie_zglaszal"), ("Skąd macie mój numer?", "objection_skad")],
 "Pauza po imieniu. Nie mów na początku 'wymiana' ani 'nowy model'.")

step("hook", "Bezpłatny przegląd z dojazdem",
 "Zostawili Państwo u nas kontakt w sprawie swojego odkurzacza wodnego. W tym miesiącu robimy w Państwa okolicy BEZPŁATNE PRZEGLĄDY.\n\nPrzyjeżdża nasz doradca, sprawdza silnik, separator i szczotki, mówi, co wymaga uwagi, i ocenia, ile urządzenie jest dziś warte.\n\nDla par dojazd i przegląd są całkowicie bezpłatne.\n\nSkoro przegląd i dojazd są za darmo, to warto z tego skorzystać, prawda?",
 [("Tak / Może", "kw_stan"), ("Ile to kosztuje?", "objection_cena"), ("Co sprzedajecie?", "objection_sprzedaz"),
  ("Działa, nie chcę wymieniać", "objection_dziala"), ("Zepsuty / nie działa", "objection_zepsuty"),
  ("Mam inną markę", "objection_marka"), ("Muszę pomyśleć", "objection_pomyslec"), ("Nie, dziękuję", "objection_niezainteresowany")],
 "Kluczowe słowa: BEZPŁATNY PRZEGLĄD, DARMOWY DOJAZD. ZASADA: każda wypowiedź kończy się pytaniem, na które klient mówi 'tak' (…prawda? …zgodzi się Pani?). Dodawaj imię w wołaczu: 'prawda, Pani Krysiu?'. Po pytaniu milcz i czekaj.")

step("kw_stan", "Stan urządzenia",
 "Jak się teraz sprawuje? Pracuje głośniej, coś szwankuje?\n\nI ile ma mniej więcej lat?",
 [("Działa OK", "kw_para"), ("Ma problemy", "kw_para"), ("Ile to kosztuje?", "objection_cena")],
 "ZAPISZ w notatkach: marka, wiek, co szwankuje. Doradca to przeczyta.")

step("kw_para", "Sama osoba czy para",
 "A podczas wizyty będzie Pani sama, czy z mężem? (do mężczyzny: sam, czy z żoną?)",
 [("Para", "para_oboje"), ("Osoba samotna", "book_sam"), ("Nie wpuszczam obcych", "objection_obcy"), ("Po co mi to w tym wieku?", "objection_wiek")],
 "Słuchaj 'ja/mój' czy 'my/nasz'. Wdowie lub wdowcowi nie zadajemy pytania o współmałżonka.")

step("para_oboje", "Oboje = dojazd i przegląd gratis",
 "Świetnie. Najlepiej, żebyście Państwo byli oboje. Wtedy dojazd i przegląd są bez żadnych kosztów, a doradca omówi wszystko z Wami za jednym razem i nie musi przyjeżdżać drugi raz.\n\nBardziej pasuje [DZIEŃ 1] o 17, czy [DZIEŃ 2] o 19?",
 [("Tak, oboje będziemy", "book_termin"), ("Muszę zapytać męża/żonę", "objection_maz"), ("W pracy / nie będzie", "rebuttal_praca"),
  ("Sam/sama decyduję", "rebuttal_sam_decyduje"), ("Nie obchodzi go/jej", "rebuttal_nie_obchodzi"), ("Pracuje na zmiany", "rebuttal_zmiany")],
 "Zawsze DWA terminy do wyboru. Ton pewności: zakładasz, że będą oboje.")

step("book_sam", "Termin – osoba samotna",
 "Świetnie. Bardziej pasuje [DZIEŃ] rano, około 10, czy po południu, około 14?",
 [("Wybrał termin", "book_termin"), ("Nie mam czasu", "objection_czas")])

step("book_termin", "Zapisanie terminu",
 "Zapisuję: [DZIEŃ, DATA] o godzinie [GODZINA].\n\nAdres to [ADRES], zgadza się?",
 [("Tak, zgadza się", "confirm")],
 "Wybierz poniżej dzień i godzinę. Adres wpisuj po kolei w okienka: ulica (kliknij podpowiedź, uzupełni miejscowość), nr domu, nr mieszkania. Kod podpowie mapa, potwierdź go z klientem. Na wsi bez ulic: ulica pusta, miejscowość wybierz z listy (z powiatem), potem numer. Po kliknięciu UMÓWIONO karta sama przejdzie do UMÓWIONE POKAZY z datą, a klient dostanie SMS.")
S["book_termin"]["picker"] = "termin"

step("confirm", "Potwierdzenie",
 "Doskonale. Jeszcze krótko:\n\n1. Proszę przygotować odkurzacz z akcesoriami, żeby doradca mógł go sprawdzić.\n2. Dziś dostanie Pani SMS z potwierdzeniem, a doradca zadzwoni dzień wcześniej.\n3. (para) Proszę, żebyście byli Państwo oboje, wtedy dojazd i przegląd są gratis.\n\nPrzy okazji doradca pokaże nowy model, który właśnie wchodzi. Jeśli Państwo zechcą, zobaczycie, ile byłby wart obecny sprzęt w rozliczeniu. Niczego nie musicie.\n\nZapisze sobie Pani ten termin w kalendarzu, dobrze? Do zobaczenia [DZIEŃ]!",
 [("UMÓWIONO - Zapisz", None)],
 "Zdanie o nowym modelu mów ZAWSZE, bo wtedy klient nie odwołuje wizyty. Kliknij UMÓWIONO: termin, notatki i SMS zrobią się same.")

# --- rebuttale "oboje" ---
step("objection_maz", "Muszę zapytać męża/żonę",
 "Świetnie, i tak zapraszamy Państwa oboje. Kiedy mąż jest w domu: wieczorem w tygodniu, czy w sobotę?",
 [("Podała termin", "book_termin"), ("Najpierw zapyta", "rebuttal_ostateczny")])
step("rebuttal_praca", "W pracy / nie będzie",
 "Jasne, właśnie dlatego pytam wcześniej. Doradcy jeżdżą też wieczorami i w soboty. Kiedy macie Państwo spokojniejszy wieczór: w tygodniu po 18, czy w sobotę?",
 [("OK, znajdziemy termin", "book_termin"), ("Nadal opór", "rebuttal_ostateczny")])
step("rebuttal_sam_decyduje", "Sam/sama decyduję",
 "Oczywiście, wierzę. Ten bezpłatny termin z dojazdem mamy dla par, bo doradca omawia wszystko raz: stan sprzętu, co wymaga uwagi, ile jest wart. Potem nie trzeba nic tłumaczyć w domu ani umawiać drugi raz.\n\nKiedy będziecie Państwo razem? Może sobota?",
 [("OK, wspólny termin", "book_termin"), ("Nadal sam/sama", "rebuttal_ostateczny")])
step("rebuttal_nie_obchodzi", "Nie obchodzi go/jej",
 "Rozumiem. Nie musi się niczym interesować, wystarczy, że będzie w domu, wtedy dojazd i przegląd są gratis. Pasuje wieczór w tygodniu, czy sobota?",
 [("OK, spróbuję", "book_termin"), ("Na pewno nie będzie", "rebuttal_ostateczny")])
step("rebuttal_zmiany", "Praca zmianowa",
 "Rozumiem, to bywa trudne. Kiedy w najbliższych dwóch tygodniach macie Państwo dzień, kiedy oboje jesteście w domu? Dostosujemy się do grafiku.",
 [("Za tydzień-dwa", "book_termin"), ("Ciężko ustalić", "rebuttal_ostateczny")])
step("rebuttal_ostateczny", "Oddzwonienie",
 "Rozumiem. Zróbmy tak: porozmawia Pani z mężem, a ja zadzwonię jutro o tej samej porze i ustalimy termin. Pasuje?",
 [("OK, zadzwoń jutro", "callback_scheduled"), ("Nie, rezygnuję", "end_not_interested")],
 "Para bez drugiej osoby = oddzwonienie, nie umawiaj na jedną nogę. Ustaw datę na karcie.")

# --- obiekcje ---
step("objection_czas", "Nie mam czasu",
 "Rozumiem. Zadzwonić wieczorem, koło 18, czy jutro przed południem?",
 [("Wieczorem / jutro", "callback_scheduled"), ("Dobra, mów", "hook"), ("Ja zadzwonię", "end_callback_client")])
step("objection_cena", "Ile to kosztuje?",
 "Przegląd i dojazd nic nie kosztują, jeśli będziecie Państwo oboje. Doradca sprawdzi urządzenie i powie, w jakim jest stanie, bez żadnych opłat i zobowiązań. Skoro to nic nie kosztuje, to warto się spotkać, prawda?",
 [("Tak", "kw_stan"), ("Pyta o cenę nowego", "objection_cena_nowy"), ("Nie, dziękuję", "end_not_interested")])
step("objection_cena_nowy", "Ile kosztuje nowy?",
 "To zależy od konfiguracji i od tego, ile wart jest Pani obecny sprzęt. Tego nie da się uczciwie powiedzieć przez telefon. Doradca policzy na miejscu, bez zobowiązań. A przegląd i tak jest za darmo, więc warto najpierw sprawdzić, ile jest wart Pani sprzęt, zgodzi się Pani?",
 [("Tak", "kw_stan"), ("Za drogie / nie stać mnie", "objection_drogo"), ("Nie, dziękuję", "end_not_interested")],
 "Nie podawaj kwot ani marki nowego modelu.")
step("objection_drogo", "Za drogie",
 "Rozumiem. Przegląd jest bezpłatny, a nowego modelu nikt nie każe kupować. Zobaczy Pani i zdecyduje sama. A sprawdzić za darmo, w jakim stanie jest Pani odkurzacz, zawsze warto, prawda?",
 [("Tak", "kw_stan"), ("Nie", "end_not_interested")])
step("objection_sprzedaz", "Co sprzedajecie?",
 "Przez telefon nic. Umawiam tylko bezpłatny przegląd Pani odkurzacza. Doradca przy okazji pokaże nowy model, ale co Pani z tym zrobi, to wyłącznie Pani decyzja. Uczciwie postawiona sprawa, prawda?",
 [("Tak", "kw_stan"), ("Nie, dziękuję", "end_not_interested")],
 "Mów wprost i spokojnie. Szczerość = mniej odwołanych wizyt.")
step("objection_dziala", "Działa, nie chcę wymieniać",
 "I bardzo dobrze. Nikt nie każe wymieniać. Przegląd jest po to, żeby działał dalej: sprawdzimy silnik i szczotki, zanim coś padnie. Lepiej sprawdzić teraz za darmo, niż potem płacić za naprawę, prawda?",
 [("Tak", "kw_stan"), ("Nie potrzebuję", "end_not_interested")])
step("objection_zepsuty", "Zepsuty / nie działa",
 "Tym bardziej warto. Doradca zobaczy, co się stało, i powie, co dalej. W związku z tym, że mamy darmowy dojazd, to chyba warto się z nami spotkać, prawda?",
 [("Tak", "kw_para"), ("Nie, dziękuję", "end_not_interested")],
 "ZAPISZ, co się zepsuło.")
step("objection_marka", "Inna marka",
 "Przeglądamy różne odkurzacze wodne, nie tylko jedną markę. Jaki ma Pani model i jak się sprawuje?",
 [("Podała", "kw_stan"), ("Nie, dziękuję", "end_not_interested")],
 "ZAPISZ markę: Rainbow / Roboclean / Ritello / PowerMed / inna.")
step("objection_pomyslec", "Muszę pomyśleć",
 "Jasne. Co konkretnie chciałaby Pani przemyśleć?",
 [("Cenę", "objection_cena"), ("Zapytać męża/żonę", "objection_maz"), ("Nie ma czasu", "objection_czas"),
  ("Nadal chce pomyśleć", "callback"), ("Nie, dziękuję", "end_not_interested")],
 "Słuchaj. Prawdziwy powód zwykle wychodzi teraz.")
step("objection_niezainteresowany", "Nie jestem zainteresowany",
 "Rozumiem. Mogę w 20 sekund powiedzieć, dlaczego dzwonię? Potem sama Pani zdecyduje.",
 [("OK, słucham", "hook"), ("Nie", "end_not_interested")],
 "Drugie 'nie' = dziękujesz i kończysz.")
step("objection_nie_zglaszal", "Nie zgłaszałem się",
 "Przepraszam, możliwe, że wypełniał ktoś z rodziny. Tak czy inaczej, robimy w okolicy bezpłatne przeglądy odkurzaczy wodnych. Mają Państwo taki w domu?",
 [("Tak, mamy", "hook"), ("Nie mam odkurzacza wodnego", "end_no_device"), ("Nie, dziękuję", "end_not_interested")])
step("objection_skad", "Skąd macie numer?",
 "Zostawiła Pani kontakt w formularzu, na Facebooku albo na naszej stronie. Jeśli wypełniał ktoś z rodziny, nic się nie stało. Skoro już jesteśmy w kontakcie, powiem w dwóch zdaniach, o co chodzi, dobrze?",
 [("Aha, OK", "hook"), ("Nie zgłaszałem się", "objection_nie_zglaszal"), ("Nie, dziękuję", "end_not_interested")],
 "Data zgłoszenia jest na karcie Trello.")
step("objection_obcy", "Nie wpuszczam obcych",
 "Rozumiem. Doradca ma identyfikator, a dzień wcześniej dostanie Pani SMS i telefon. Może też Pani oddzwonić na ten numer i sprawdzić. Przy takich zabezpieczeniach może Pani być spokojna, prawda?",
 [("Tak", "kw_para"), ("Nie", "end_not_interested")])
step("objection_wiek", "Po co mi to w tym wieku?",
 "Właśnie dlatego. Czyste powietrze w domu to mniej kurzu i alergenów dla płuc. A przegląd jest za darmo, nic Pani nie traci. O zdrowie warto dbać w każdym wieku, prawda?",
 [("Tak", "kw_para"), ("Nie", "end_not_interested")],
 "Seniorzy: mów wolniej, daj czas na odpowiedź, bez presji.")

step("callback", "Ponowny kontakt",
 "Jasne. Oddzwonię jutro. Bardziej pasuje przed południem, czy po południu?",
 [("Przed południem", "callback_scheduled"), ("Po południu", "callback_scheduled"), ("Ja zadzwonię", "end_callback_client")],
 "Nie pytasz CZY, tylko KIEDY.")
step("callback_scheduled", "Zaplanowano oddzwonienie",
 "Super, zapisuję i oddzwonię [DZIEŃ] o [GODZINA]. Dziękuję, do usłyszenia!",
 [("ODDZWONIĆ - Zapisz", None)],
 "Wybierz poniżej, kiedy oddzwonić. Karta sama przejdzie do DO ODDZWONIENIA z przypomnieniem.")
S["callback_scheduled"]["picker"] = "oddzwonienie"
step("end_wrong_number", "Zły numer", "Przepraszam za pomyłkę. Miłego dnia!", [("ZŁY NUMER - Zapisz", None)])
step("end_not_interested", "Nie zainteresowany", "Rozumiem. Dziękuję za rozmowę. Miłego dnia!", [("NIE ZAINTERESOWANY", None)],
 "Wpisz w notatkach jednym słowem, dlaczego. Karta sama pójdzie do ODPADÓW.")
step("end_no_device", "Brak odkurzacza wodnego", "Rozumiem, przeglądy robimy dla odkurzaczy wodnych. Dziękuję i miłego dnia!", [("NIE MA RAINBOW / odkurzacza wodnego", None)])
step("end_callback_client", "Klient oddzwoni", "Oczywiście. Nasz numer wyświetli się w telefonie. Miłego dnia!", [("KLIENT ODDZWONI", None)])

data = {"name": "WYMIANA Rainbow", "version": "7.2_Czytelnosc_SYSTEMRAINBOW_2026-12", "campaign": "wymiana", "steps": S}
# walidacja grafu
bad = [(k, r["next"]) for k, v in S.items() for r in v["responses"] if r["next"] is not None and r["next"] not in S]
reach, todo = set(), ["start"]
while todo:
    k = todo.pop()
    if k in reach: continue
    reach.add(k); todo += [r["next"] for r in S[k]["responses"] if r["next"]]
print("krokow", len(S), "zle linki", bad, "nieosiagalne", set(S) - reach)
if bad: sys.exit(1)
repo = sys.argv[1]
json.dump(data, open(f"{repo}/scripts/rainbow-wymiana.json", "w"), ensure_ascii=False, indent=2)
html = open(f"{repo}/script-popup.html").read()
pat = re.compile(r"SCRIPTS\.wymiana = \{.*?\};\n", re.S)
assert len(pat.findall(html)) == 1
html = pat.sub(lambda m: "SCRIPTS.wymiana = " + json.dumps(data, ensure_ascii=False) + ";\n", html)
html = html.replace("// Kampania 2: WYMIANA stary na nowy (Belfort Straight Line + DLF + Panic Button)", "// Kampania: WYMIANA - v5.0 bezplatny przeglad z dojazdem dla par (2026-12)")
open(f"{repo}/script-popup.html", "w").write(html)
print("zapisane")
