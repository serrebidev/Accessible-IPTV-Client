<!--
Podręcznik użytkownika Accessible IPTV Client, po polsku. Wzorzec angielski
znajduje się w docs/help/en.md. Uwaga dla tłumaczy: identyfikatory
{#topic ID} zostawić bez zmian; tłumaczyć tylko tekst nagłówka. Jeszcze
nietłumaczoną sekcję można po prostu pominąć; F1 otworzy wtedy sekcję
angielską.
-->

# Podręcznik użytkownika Accessible IPTV Client {#user-guide}

Accessible IPTV Client odtwarza telewizję na żywo, radio i wideo na żądanie od dostawców IPTV. Jest zbudowany dla klawiatury i czytników ekranu, takich jak NVDA, JAWS, Narrator i Orca, i radzi sobie z bardzo dużymi playlistami i programami telewizyjnymi.

Ten podręcznik opisuje każdą część programu. Naciśnij F1 w dowolnym miejscu programu, aby otworzyć go w sekcji o tym, czego właśnie używasz.

## Korzystanie z podręcznika {#using-help}

Okno podręcznika ma cztery części, w kolejności tabulacji:

- Tematy: lista sekcji. Przesuwanie się po niej strzałkami przesuwa tekst podręcznika do tej sekcji. Enter przechodzi od razu do tekstu.
- Tekst podręcznika: cały podręcznik jako jeden dokument tylko do odczytu. Czytaj go strzałkami lub poleceniem ciągłego czytania czytnika ekranu; zaznaczanie i kopiowanie tekstu działa jak w każdym dokumencie.
- Znajdź: wpisz słowo i naciśnij Enter, aby przejść do następnego miejsca, gdzie występuje.
- Zamknij.

Klawisze w oknie podręcznika:

- Ctrl+F: przejście do pola Znajdź.
- F3: znalezienie następnego trafienia. Shift+F3: znalezienie poprzedniego.
- F1: powrót do tej sekcji.
- Escape: zamknięcie podręcznika i powrót tam, gdzie byłeś.

F1 jest wrażliwe na kontekst. Naciśnięte na pozycji menu, w oknie dialogowym, we wbudowanym odtwarzaczu albo na kontrolce okna głównego otwiera podręcznik w sekcji o tym elemencie. Tam, gdzie sekcja jeszcze nie powstała, podręcznik otwiera się na początku. Pomoc > Podręcznik użytkownika zawsze otwiera go na początku.

Podręcznik jest częścią programu, więc działa bez połączenia z internetem. Jest pokazywany w języku interfejsu programu, gdy istnieje tłumaczenie, w przeciwnym razie po angielsku.

## Pierwsze kroki {#getting-started}

1. Otwórz Plik > Menedżer playlist (Ctrl+M) i dodaj swojego dostawcę: plik lub adres playlisty M3U, konto Xtream Codes albo konto Stalker Portal. Wybierz OK. Kanały ładują się w tle.
2. Jeśli dostawca daje ci adres przewodnika po programach (EPG), dodaj go w Plik > Menedżer EPG (Ctrl+E). Konta Xtream Codes mogą dodać go za ciebie.
3. Zaimportuj przewodnik poleceniem Plik > Importuj EPG do bazy danych (Ctrl+I). To działa w tle i daje znać, gdy skończy.
4. Wybierz kategorię, wybierz kanał i naciśnij Enter, aby go odtworzyć.

Playlisty, źródła przewodnika i ustawienia są zachowywane między sesjami, więc trzeba to zrobić tylko raz.

## Okno główne {#main-window}

Okno główne to miejsce, gdzie przeglądasz i odtwarzasz kanały. Tab przechodzi przez jego kontrolki w tej kolejności, a Shift+Tab wraca:

1. Widok playlisty: którą playlistę przeglądać.
2. Kategorie: grupy kanałów.
3. Szukaj: filtruje listę kanałów.
4. Kanały: kanały wybranej kategorii albo wyniki wyszukiwania.
5. Opis odcinka: co leci teraz na podświetlonym kanale.
6. Adres URL strumienia: adres podświetlonego kanału, widoczny tylko gdy Opcje > Pokaż adres URL strumienia jest włączone.

Po ostatniej kontrolce Tab wraca do pierwszej.

W Linuksie menu opisywane w tym podręczniku są pod przyciskiem Menu u góry okna.

### Widok playlisty {#playlist-view}

Gdy masz więcej niż jedną playlistę, lista Widok playlisty wybiera, co pokazują kategorie i kanały: wszystkie playlisty albo jedną. Twój wybór jest zapamiętywany.

### Kategorie {#categories}

Lista kategorii zawiera grupy kanałów z twoich playlist. Jej pierwsze wiersze to Wszystkie kanały, a po dodaniu ich - Ulubione. Każdy wiersz podaje, ile kanałów zawiera.

- Strzałki góra i dół przechodzą przez kategorie bez zmieniania listy kanałów, więc możesz ich najpierw posłuchać.
- Enter otwiera podświetloną kategorię i przechodzi do listy kanałów.
- Tab otwiera podświetloną kategorię i przechodzi do pola Szukaj.
- Strzałki lewo i prawo zwijają i rozwijają kategorię z podgrupami.

Na kategorii klawisz aplikacji albo Shift+F10 oferuje polecenia Ukryj i Wybierz kategorie. Ukryta kategoria nie pojawia się na liście kategorii, w sekcji Wszystkie kanały ani w wyszukiwaniu; jej ulubione kanały pozostają w Ulubionych. Widok > Wybierz kategorie pokazuje każdą kategorię z polem wyboru, więc można ukryć lub pokazać wiele naraz. Kanały na żywo i wideo na żądanie mają osobne listy.

### Wyszukiwanie {#search}

Wpisz nazwę kanału lub jej fragment i naciśnij Enter albo Tab. Wyczyść pole i naciśnij Enter, aby ponownie wyświetlić całą kategorię. Aby wyszukać nadawaną właśnie audycję według tytułu, naciśnij Ctrl+W i użyj filtra.

### Lista kanałów {#channel-list}

Lista kanałów pokazuje kanały wybranej kategorii albo wyszukiwania.

- Enter odtwarza podświetlony kanał.
- Klawisz aplikacji, Shift+F10 albo klik prawym przyciskiem otwiera menu kanału: Odtwórz, Dodaj do ulubionych albo Usuń z ulubionych, Nagraj albo Zatrzymaj nagrywanie, Zaplanuj nagrywanie, Pokaż EPG..., oraz Powtórki dla kanałów, które mają archiwum.
- Ctrl+D dodaje kanał do ulubionych albo usuwa go. W kategorii Ulubione usuwa go klawisz Delete.
- Ctrl+Shift+R rozpoczyna nagrywanie kanału; naciśnięte ponownie, je zatrzymuje.
- Ctrl+G pyta o numer kanału i odtwarza pasujący kanał. Ctrl+0 powoduje powrót do poprzedniego kanału, a Ctrl+H otwiera Ostatnio oglądane.
- Ctrl+Shift+I ogłasza bieżący kanał, godziny programu, następny program i stan nagrywania bez przesuwania fokusu.

Ulubione kanały są oznaczone „(Ulubione)", a każdy wiersz podaje też audycję właśnie nadawaną, gdy przewodnik ją zna. Gdy wyszukiwanie znalazło też audycje, jego wiersze podają audycję i kanał, na którym leci.

Ctrl+Page Down i Ctrl+Page Up odtwarzają następny i poprzedni kanał z listy na ekranie. Widok > Sortuj kanały układa listę według listy odtwarzania, nazwy albo numeru kanału lub umieszcza najnowsze filmy i seriale na początku.

### Opis odcinka i adres URL strumienia {#episode-description}

Tab z listy kanałów dochodzi do Opisu odcinka: audycja nadawana teraz na podświetlonym kanale, z czasami i opisem, oraz co leci dalej. Shift+Tab wraca od razu do listy kanałów. Tekst podąża za podświetlonym kanałem.

Gdy Opcje > Pokaż adres URL strumienia jest włączone, pole Adres URL strumienia przychodzi Tab później. Pokazuje adres kanału, co może pomóc przy zgłaszaniu problemu. Większość ludzi zostawia je wyłączone.

## Ulubione {#favorites}

Ulubione trzymają w jednym miejscu kanały, które oglądasz najczęściej. Naciśnij Ctrl+D na kanale, użyj jego menu albo Widok > Dodaj do ulubionych. Ulubione pojawiają się w kategorii Ulubione blisko początku listy kategorii, a Widok > Przejdź do ulubionych zaprowadzi cię tam.

Aby usunąć ulubiony kanał, naciśnij na nim ponownie Ctrl+D albo naciśnij Delete w kategorii Ulubione.

Ulubione są zapisywane według dostawcy i kanału, nie według adresu strumienia, więc przeżywają odświeżenie playlisty. Nic o twoim koncie nie jest z nimi zapisywane.

Widok > Ostatnio oglądane zawiera listę kanałów, z których korzystałeś. Widok > Poprzedni kanał (Ctrl+0) powoduje powrót do kanału, który oglądałeś wcześniej.

W oknie list ulubionych można wyeksportować jedną listę wraz z kolejnością kanałów, bez adresów strumieni i danych logowania. Na drugim komputerze zaimportuj ją pod nową nazwą. Sprawdź dopasowania i w razie wątpliwości wybierz lokalny kanał. Nieprzypisane pozycje zachowają swoją kolejność i można je dopasować później.

## Wideo na żądanie {#video-on-demand}

Widok > Wideo na żądanie (filmy && seriale) przełącza listę kategorii z kanałów na żywo na filmy i seriale twojego dostawcy. Kategorie nazywają się Movies albo Series, po czym następuje kategoria dostawcy. Wybranie serialu wypisuje jego odcinki w kolejności sezonów i odcinków. Naciśnij Enter, aby odtworzyć film albo odcinek.

Widok > Telewizja na żywo && Powtórki wraca do kanałów na żywo. Pole wyszukiwania czyści się przy przełączeniu.

Wideo na żądanie działa najlepiej z kontami Xtream Codes, które porządnie opisują swój katalog. Dla zwykłych playlist M3U program rozpoznaje filmy i seriale po nazwach grup i numeracji odcinków.

Odtwarzacz > Automatycznie odtwarzaj następny odcinek jest domyślnie wyłączone. Po włączeniu prawidłowo zakończony odcinek uruchamia dziesięciosekundowe odliczanie do kolejnego rozpoznanego odcinka. Odtwórz teraz zaczyna od razu; Anuluj lub Escape zatrzymuje kontynuację. Ręczne zatrzymanie i przedwczesny błąd jej nie uruchamiają. Zmiana odtwarzania lub listy unieważnia nieaktualną kontynuację; bez jednoznacznego następnego odcinka odtwarzanie kończy się.

Odtwarzanie > Poprzedni odcinek (Ctrl+PageUp) i Następny odcinek (Ctrl+PageDown) przełączają odcinki bieżącego serialu. Skróty można zmienić. Podczas wyszukiwania odtwarzanie trwa nadal. Niedostępny lub niejednoznaczny odcinek nie powoduje przełączenia. Nowe odtwarzanie lub zmiana listy unieważnia poprzednie wyszukiwanie.

Kontynuuj oglądanie pozwala wybrać typ: wideo na żądanie lub nagrania. Lokalne pozycje są przechowywane osobno. Sprawdzanie przeszukuje w tle tylko skonfigurowane foldery i wymaga zgodnej ścieżki oraz cech pliku. Brakujące lub zastąpione pliki nie są odtwarzane. Usuwanie lub czyszczenie pozycji dotyczy tylko wybranego typu.

Wszystkie filmy i seriale, na początku listy kategorii, zawiera cały katalog, więc wyszukiwanie tam obejmuje każdą kategorię. Ctrl+D dodaje film lub serial do Ulubionych, które pojawiają się wtedy jako kategoria. Klawisz aplikacji na tytule oferuje też Pobierz, które zapisuje film lub odcinek razem z nagraniami, oraz Szczegóły, które odczytują fabułę, obsadę, gatunek i ocenę, jeśli dostawca je ma.

## Menedżer playlist {#playlist-manager}

Plik > Menedżer playlist (Ctrl+M) wypisuje twoje źródła playlist. Otwiera się z fokusem na liście.

- Dodaj plik: playlista M3U albo M3U8 na twoim komputerze.
- Dodaj URL: internetowy adres playlisty M3U.
- Dodaj Xtream Codes: konto Xtream Codes.
- Dodaj Stalker Portal: konto portalu Stalker (MAG).

Na źródle na liście klawisz aplikacji albo Shift+F10 otwiera jego menu: Kopiuj adres URL, Zmień nazwę (F2) i Usuń (Delete). Nadana źródłu nazwa jest tylko etykietą; nie zmienia źródła.

Odśwież (F5) w tym samym menu ponownie pobiera tę listę odtwarzania, wczytuje kanały od nowa i informuje o zakończeniu. Nową listę trzeba najpierw zapisać przyciskiem OK. Listy odtwarzania są też odświeżane przy każdym uruchomieniu programu i co trzy godziny. Odświeżana jest tylko zaznaczona lista; pozostałe zachowują swoje kanały. Aby odświeżyć wszystkie listy, najpierw naciśnij Ctrl+A na liście.

Wybierz OK, aby zachować zmiany, albo Anuluj, aby je porzucić. Po OK kanały ładują się na nowo.

Edytuj (Ctrl+E) w tym samym menu zmienia adres źródła lub dane konta. Edytowane konto zachowuje ulubione i ukryte kategorie.

### Konta Xtream Codes {#xtream-codes}

Konto Xtream Codes potrzebuje adresu serwera, nazwy użytkownika i hasła, które daje dostawca. Nazwa to twoja własna etykieta konta. Zostaw zaznaczone „Automatycznie dodaj adres URL XMLTV", aby przewodnik dostawcy trafił równocześnie do Menedżera EPG.

Konta Xtream Codes dają też wideo na żądanie, powtórki tam, gdzie dostawca je oferuje, oraz stan konta pod Plik > Informacje o koncie.

### Konta Stalker Portal {#stalker-portal}

Konto Stalker Portal potrzebuje adresu portalu i adresu MAC, który dostawca zarejestrował dla ciebie. Niektóre portale chcą też nazwy użytkownika i hasła. „Losowy MAC" wymyśla nowy adres MAC, przydatne tylko wtedy, gdy dostawca każe ci wybrać jeden. „Spróbuj dodać XMLTV dostawcy" dodaje przewodnik portalu, gdy go ma.

## Przewodnik po programach (EPG) {#epg}

Przewodnik po programach, czyli EPG, mówi, co leci na każdym kanale teraz i później. Pochodzi z plików XMLTV publikowanych przez dostawcę albo inne źródło. Program importuje je do lokalnej bazy danych i używa jej do opisu odcinka, Teraz w programie, Pokaż EPG..., list powtórek i wyszukiwań.

Widok > Przypisz przewodnik po programach pozwala wybrać kanał przewodnika dla zaznaczonego kanału na żywo. Wyszukaj nazwę lub identyfikator, zaznacz pozycję i naciśnij OK. Użyj dopasowania automatycznego usuwa ręczne przypisanie. Wybór jest zapisywany osobno dla każdej listy lub dostawcy i obowiązuje w tytułach programów, przewodniku, wyszukiwaniu oraz planowaniu nagrań. Jeśli wybrany identyfikator zniknie po imporcie, dane programu pozostaną niedostępne do czasu poprawienia przypisania lub przywrócenia automatycznego dopasowania.

### Menedżer EPG {#epg-manager}

Plik > Menedżer EPG (Ctrl+E) wypisuje twoje źródła przewodnika.

- Dodaj plik: plik XMLTV na komputerze (.xml albo .xml.gz).
- Dodaj URL: internetowy adres przewodnika XMLTV.

Używaj też EPG wskazanego przez każdą playlistę: wiele playlist podaje własny EPG w pierwszym wierszu. Dopóki to pole jest zaznaczone (domyślnie jest), te EPG są importowane razem z powyższymi źródłami, a EPG, który już dodano, nie jest importowany dwa razy.

Klawisz aplikacji albo Shift+F10 na źródle otwiera jego menu: Kopiuj adres URL, Zmień nazwę (F2) i Usuń (Delete). Wybierz OK, aby zachować zmiany.

Edytuj (Ctrl+E) zmienia adres przewodnika. Jeśli godziny przewodnika są błędne o stałą wartość, Opcje > Przesunięcie czasu przewodnika przesuwa je wcześniej lub później o podaną liczbę minut, a potem importuje przewodniki ponownie.

### Importowanie przewodnika {#import-epg}

Plik > Importuj EPG do bazy danych (Ctrl+I) pobiera każde źródło przewodnika i ładuje je do bazy przewodnika. To działa w tle, więc możesz dalej oglądać i przeglądać, a komunikat daje znać, gdy skończy. Duże przewodniki mogą zająć kilka minut.

Przewodnik jest też od czasu do czasu odświeżany automatycznie, po cichu. Kanały są parowane z przewodnikiem po identyfikatorze i nazwach, łącznie ze zwykłymi wariantami kraju i jakości w nazwach kanałów.

Jeśli zaimportowany przewodnik nie pojawia się dla kanału, sprawdź, czy jedno z twoich źródeł go obejmuje, i zaimportuj ponownie. Importowanie prowadzi szczegółowy dziennik; zobacz Rozwiązywanie problemów.

### Teraz w programie {#whats-on-now}

W programie według godziny podaj lokalną datę i godzinę. Wybierz wszystkie kanały, ulubione albo nazwaną listę i naciśnij Pokaż audycje. Każdy wiersz zawiera kanał, tytuł oraz godziny rozpoczęcia i zakończenia. Dla zaznaczonej audycji możesz zaplanować nagranie lub ustawić przypomnienie.

Plik > Teraz w programie (Ctrl+W) wypisuje każdą audycję nadawaną teraz na wszystkich kanałach, w formie „audycja - kanał".

- Wpisywanie liter przeskakuje do pierwszej audycji zaczynającej się od nich.
- Tab przechodzi do pola Filtr; wpisywanie tam zwęża listę do pasujących audycji albo kanałów.
- Enter albo przycisk Odtwórz odtwarza kanał.
- Zaplanuj nagrywanie, albo menu audycji, planuje jej nagranie.
- Escape zamyka okno.

W przewodniku według czasu wybierz audycję i otwórz Szczegóły audycji. Możesz odczytać opis, tytuł i numer odcinka, jeśli podano je w przewodniku. Escape przenosi z powrotem do zaznaczonego wiersza.

### Przewodnik kanału (Pokaż EPG) {#channel-epg}

Pokaż EPG..., w menu kanału, wypisuje audycje tego kanału od nadawanej teraz po tyle, ile przewodnik ma. Audycja nadawana teraz idzie pierwsza.

- Tab przełącza między listą a opisem podświetlonej audycji.
- Klawisz aplikacji albo Shift+F10 na audycji oferuje Zaplanuj nagrywanie.
- Escape zamyka okno.

Przypomnienie oferuje Przypomnij ponownie za 5 minut oraz, przed rozpoczęciem, Przypomnij na początku programu. Odroczenie jest zapisywane i zachowywane po ponownym uruchomieniu; musi przypadać przed końcem programu. Zamknij potwierdza komunikat. Aplikacja musi działać; przypomnienia nie wybudzają komputera.

Eksportuj do kalendarza w menu kontekstowym programu lub dla wybranego przypomnienia zapisuje plik .ics. Zawiera tytuł, kanał oraz początek i koniec w UTC, które kalendarz może wyświetlić w swojej strefie. Nie planuje nagrywania ani wybudzenia i nie uruchamia odtwarzania.

W przypomnieniach o audycjach otwórz przegląd zmian w programie telewizyjnym. Porównaj wcześniejszą i nową godzinę i potwierdź zmianę. Jeśli powiadomienie zostało odroczone, możesz zachować odstęp względem nowej godziny rozpoczęcia lub przywrócić zwykłe wyprzedzenie. Zaznacz pole powiadomień, aby otrzymywać takie informacje po aktualizacji programu.

## Powtórki {#catch-up}

Kanały, które trzymają archiwum, pozwalają oglądać audycje już nadane. Takie kanały mają Powtórki w swoim menu na liście kanałów. Otwiera okno powtórek kanału, wypisujące jego dawne audycje z datą i godziną.

- Strzałki góra i dół przechodzą przez audycje.
- Enter odtwarza podświetloną audycję.
- Klawisz aplikacji albo Shift+F10 otwiera jej menu: Otwórz, aby ją odtworzyć, i Pobierz, aby zapisać ją do pliku.
- Tab przechodzi do opisu audycji i z powrotem.
- Escape zamyka okno.

Po obejrzeniu audycji z powtórek i zamknięciu wbudowanego odtwarzacza wracasz do listy powtórek na tej samej audycji.

Jak daleko wstecz możesz sięgnąć, zależy od dostawcy, zwykle to kilka dni.

### Pobieranie powtórek {#catch-up-downloads}

Pobierz zapisuje audycję z powtórek do twojego folderu pobierania (zobacz Nagrania), nazwaną po kanale i nadaniu audycji. Każde pobieranie ma własne okno z postępem, upływającym czasem, pozostałym czasem i rozmiarem do tej pory, wszystko w jednym polu tylko do odczytu.

- Escape albo zamknięcie okna je ukrywa; pobieranie trwa dalej.
- Widok > Pokaż pobierane (Ctrl+Shift+D) przyprowadza okna pobierania z powrotem.
- Anuluj zatrzymuje pobieranie po zapytaniu o potwierdzenie. Anulowanego pobierania nie można wznowić.

Gdy pobieranie się nie powiedzie, okno mówi dlaczego i kilka razy próbuje znowu samodzielnie, gdy problem może być przejściowy. Wielu dostawców pozwala na jeden strumień naraz; zatrzymaj inne odtwarzanie tego samego konta, gdy pobieranie jest odmawiane.

## Wbudowany odtwarzacz {#built-in-player}

Wbudowany odtwarzacz odtwarza kanały wewnątrz programu. Otwiera się, gdy odtwarzasz kanał, chyba że Opcje > Pokaż odtwarzacz po naciśnięciu Enter jest wyłączone; wtedy odtwarzanie zaczyna się bez pokazywania okna.

Wbudowany odtwarzacz odtwarza przez VLC, więc VLC musi być zainstalowany na twoim komputerze; program sam nie zawiera VLC. Jeśli brakuje VLC, odtworzenie kanału poinformuje cię o tym zamiast po cichu zawieść: zainstaluj VLC 3.0 lub nowszy i spróbuj ponownie.

Jego kontrolki w kolejności tabulacji: Odtwórz/Wstrzymaj, Zatrzymaj, Nagraj, Przesyłaj, Pełny ekran, suwak Głośność i Wybierz ścieżkę dźwiękową.

Klawisze w odtwarzaczu:

- Spacja: naciska przycisk z fokusem, czyli na Odtwórz/Wstrzymaj wstrzymuje i wznawia.
- Ctrl+P: odtwarzanie albo wstrzymanie.
- Ctrl+S: zatrzymanie.
- Ctrl+R: nagrywanie tego, co oglądasz, i zatrzymanie tego nagrania.
- Strzałki góra i dół: głośność skokami po 2%. Ctrl+Góra i Ctrl+Dół: skoki po 5%.
- A: następna ścieżka audio.
- S: następna ścieżka napisów, łącznie z wyłączona. Odtwarzanie > Napisy umożliwia wybranie ścieżki lub załadowanie zewnętrznego pliku napisów.
- Shift+S: włącz lub wyłącz odczytywanie napisów.
- C: odczytaj bieżący napis albo ostatni wyświetlony.
- Page Up i Page Down: cofaj się po już wyświetlonych napisach i wracaj do najnowszego.
- I: ogłasza bieżący kanał, godziny programów, następny program i stan nagrywania.
- D: wybór urządzenia wyjścia audio.
- Ctrl+C: przesyłanie na urządzenie.
- F11: pełny ekran włączony albo wyłączony. Escape z niego wychodzi.
- Ctrl+W: ukrycie okna odtwarzacza; odtwarzanie trwa dalej.
- Ctrl+Q: zamknięcie odtwarzacza i zatrzymanie odtwarzania.

Te same polecenia są w menu Odtwarzanie odtwarzacza. Odtwarzacz sam łączy się ponownie, gdy strumień na żywo się urwie, i trzyma wybraną ścieżkę audio.

Wycisz / Włącz dźwięk wycisza wbudowany odtwarzacz bez wstrzymywania odtwarzania lub nagrywania. Domyślne skróty to Ctrl+Shift+M w oknie głównym oraz M w odtwarzaczu; oba można zmienić w ustawieniach skrótów. Wyciszenie pozostaje aktywne po zmianie kanału i ponownym połączeniu. Odtwarzacz > Zapamiętuj głośność każdego kanału jest domyślnie wyłączone. Po włączeniu zapamiętuje wybraną głośność osobno dla każdej listy lub dostawcy. Kanały bez zapisanej wartości używają ogólnej głośności odtwarzacza. Funkcje te nie zmieniają głośności czytnika ekranu.

W menu Odtwarzanie wbudowanego odtwarzacza Dodaj nazwaną zakładkę zapisuje bieżącą pozycję materiału na żądanie lub lokalnego nagrania. Wymagane są przewijanie i znany czas trwania. Nazwane zakładki pokazuje wpisy bieżącego materiału: Enter lub Przejdź do zakładki otwiera pozycję; Zmień nazwę i Usuń zarządzają wybranym wpisem. Nazwy muszą być unikalne w obrębie materiału. Łącznie można zapisać do 1000 zakładek, niezależnie od automatycznej pozycji wznowienia.

Gdy działa lokalny bufor, polecenie Odtwarzanie > Zapisz ostatnie minuty zapisuje fragment w nowym pliku MPEG-TS. Podaj długość w sekundach i nazwę pliku. Zapisywane są całe segmenty, więc fragment może zaczynać się nieco wcześniej. Eksport można anulować.

N i P odtwarzają następny i poprzedni kanał z listy w oknie głównym. Shift+I otwiera Informacje o strumieniu z rozmiarem obrazu, formatami wideo i dźwięku oraz buforem. W menu Odtwarzanie polecenie Opóźnienie dźwięku poprawia dźwięk, który wyprzedza obraz albo się za nim spóźnia w bieżącym strumieniu, a Kształt obrazu zmienia rozciągnięty lub ściśnięty obraz do czasu zamknięcia odtwarzacza.

### Ścieżki audio {#audio-tracks}

Kanały mogą nieść wiele ścieżek audio, na przykład inne języki albo audiodeskrypcję. Naciśnij A, aby przejść do następnej ścieżki, użyj Odtwarzanie > Ścieżka audio, albo Tab do Wybierz ścieżkę dźwiękową, które zawsze nazywa grającą ścieżkę.

Wybrana ścieżka jest zapamiętywana dla tego kanału i wraca następnym razem. O automatycznym wyborze zobacz Preferowana ścieżka audio.

### Odczytywanie napisów {#subtitle-speech}

Podczas odtwarzania lokalnego nagrania MKV wybierz w menu odtwarzania **Odczytaj osadzoną ścieżkę napisów**, a następnie język i ścieżkę. Gdy odczytywanie napisów jest włączone, tekst jest wypowiadany w odpowiednich momentach nagrania. Można też ponownie odsłuchać bieżący lub poprzedni napis. Ścieżki graficzne są oznaczone na liście. Zmiana źródła napisów lub zatrzymanie odtwarzania kończy odczyt tej ścieżki.

Tekst napisów pojawia się w filmie, jeśli dostarcza go strumień. Odtwarzanie > Załaduj plik z napisami przyjmuje zewnętrzny plik napisów. Włącz Odtwarzanie > Odczytuj napisy (Shift+S), a wybrany głos odczyta każdy napis z wczytanego pliku SRT, ASS, SSA lub WebVTT w chwili jego pojawienia się, także przy ukrytym oknie odtwarzacza. Bieżący napis jest też wyświetlany jako tekst na końcu elementów sterujących odtwarzacza. Wbudowany odtwarzacz nie może jeszcze odczytywać napisów zawartych w samym strumieniu.

Odtwarzanie > Odczytaj bieżący napis (C) odczytuje napis widoczny na ekranie albo ostatni wyświetlony, gdy żaden nie jest widoczny. Odtwarzanie > Poprzedni napis (Page Up) i Następny napis (Page Down) przechodzą po już wyświetlonych napisach, więc możesz ponownie usłyszeć przegapioną linię. Nigdy nie wyprzedzają odtwarzania i działają niezależnie od tego, czy Odczytuj napisy jest włączone. W systemie Windows pozycja Opcje > Czytanie napisów > Tempo głosu aplikacji… pozwala wybrać wartość od -10 do 10; 0 oznacza zwykłe tempo. Nie zmienia to prędkości odtwarzania ani ustawień czytnika ekranu.

Odtwarzanie > Synchronizacja napisów (Ctrl+Shift+T) ustawia przesunięcie do dziesięciu minut w każdą stronę, w milisekundach z krokiem 500 ms. Wartości dodatnie opóźniają wyświetlanie i odczyt napisów z pliku. Reset ustawia zero; Anuluj zachowuje poprzednią wartość. Nowy materiał resetuje ustawienie. Prędkość materiału i czytnika ekranu pozostaje bez zmian.

Podczas odtwarzania lokalnego nagrania menu odtwarzania umożliwia wyszukanie tekstu we wczytanym pliku napisów lub na osadzonej ścieżce tekstowej. Wybierz wynik i naciśnij Enter, aby przejść do tego miejsca. Możesz zmieniać prędkość od 0,75× do 2×. Wybierz normalną prędkość, aby wrócić do 1×.

W menu Odtwarzanie polecenie **Zapisz transkrypcję napisów** eksportuje ścieżkę tekstową ze znacznikami czasu. W wynikach wyszukiwania zaznacz wiersze i wybierz **Zapisz wybrane napisy**. Aby przejść do wybranego miejsca, zaznacz jeden wiersz i naciśnij Enter.

### Urządzenie wyjścia audio {#audio-output-device}

Odtwarzanie > Urządzenie wyjścia audio... (D) wybiera głośniki albo słuchawki, których używa odtwarzacz, na przykład aby odsunąć dźwięk telewizji od czytnika ekranu. Domyślne systemu podąża za domyślnym urządzeniem Windows. Wybór jest zapamiętywany.


### Korektor {#equalizer}

W oknie odtwarzacza otwórz Odtwarzanie > Korektor, aby kształtować dźwięk wbudowanego odtwarzacza. Przechodź przez kontrolki klawiszem Tab: przełącznik Włącz korektor, wybór Ustawienia wstępnego (Płaski, Wzmocnienie basów, Wzmocnienie sopranów, Wyrazistość głosu, Klasyczna, Rock, Pop, Dance, Łagodny i Słuchawki), suwak Przedwzmacniacza i dziesięć suwaków pasm od 60 Hz do 16 kHz. Klawisze strzałek zmieniają aktywny suwak o jeden decybel, od -20 do +20, a każdy suwak ogłasza swoje pasmo i wartość. Zmiany słychać od razu; wybór ustawienia wstępnego włącza korektor, a przesunięcie suwaka zmienia ustawienie na Niestandardowe. Resetuj zwraca każdy suwak do zera. OK zapisuje ustawienia; Anuluj albo Escape przywraca ustawienia, z którymi okno zostało otwarte. Ustawienia są pamiętane między sesjami i obowiązują dla każdego kanału odtwarzanego przez wbudowany odtwarzacz. Zewnętrzne odtwarzacze zachowują własne ustawienia dźwięku, więc korektor nie zmienia tego, co odtwarzają.

### Sterowanie odtwarzaczem z okna głównego {#player-from-main-window}

Menu Odtwarzacz w oknie głównym działa na wbudowanym odtwarzaczu bez przechodzenia do niego:

- Pokaż wbudowany odtwarzacz: Ctrl+Shift+J.
- Odtwórz/Wstrzymaj: Ctrl+Shift+P.
- Zatrzymaj: Ctrl+Shift+S.
- Przesyłaj / Połącz...: Ctrl+Shift+C.
- Ctrl+Góra i Ctrl+Dół zmieniają głośność.

## Odtwarzacz multimedialny {#media-player}

Opcje > Odtwarzacz multimedialny do użycia wybiera, co odtwarza twoje kanały: Wbudowany odtwarzacz, albo zewnętrzny odtwarzacz, taki jak VLC, MPC, MPC-BE, MPV, PotPlayer, Kodi albo SMPlayer. Niestandardowy odtwarzacz... pozwala wybrać każdy inny program po jego pliku.

Nagrywanie, pobieranie powtórek i przesyłanie działają tak samo przy każdym wybranym odtwarzaczu. Funkcje ścieżki audio i klawisze odtwarzacza opisane w tym podręczniku należą do wbudowanego odtwarzacza.

## Preferowana ścieżka audio {#preferred-audio-track}

Opcje > Preferowana ścieżka audio sprawia, że wbudowany odtwarzacz sam wybiera ścieżkę audio.

- „Preferuj ścieżkę audiodeskrypcji, jeśli kanał ją udostępnia" wszędzie wybiera audiodeskrypcję, gdzie jest oferowana. Rozpoznaje nazwy, jakich dostawcy naprawdę używają w wielu językach, jak audio description, AD, Audiodeskription i Hörfilm, oraz oznaczenie, jakie nadawcy kładą na takich ścieżkach.
- Pole tekstowe przyjmuje nazwy ścieżek albo języków, najbardziej pożądane najpierw, rozdzielone przecinkami, na przykład: audio description, Polish. Pozostawione puste, zostaje przy ścieżce, z którą kanał startuje.

Ścieżka wybrana ręcznie w odtwarzaczu jest zapamiętywana dla tego kanału i następnym razem ma pierwszeństwo przed tymi regułami. Ostatnia gdziekolwiek wybrana ścieżka jest używana na kanałach, gdzie nigdy nie wybrano.

Nagrania podążają za tym samym wyborem. Nagranie wyłącznie dźwiękowe trzyma tę jedną ścieżkę, którą byś słyszał, a nagranie wideo trzyma wszystkie ścieżki, oznaczając tę jako domyślną.

## Nagrania {#recordings}

W bibliotece zaznacz jedno lub kilka nagrań i dodaj je do kolejki odtwarzania. Otwórz kolejkę, aby sprawdzić kolejność. Ctrl+Strzałka w górę lub w dół przesuwa pozycję, a Delete ją usuwa. Każde nagranie jest odtwarzane od początku. Zatrzymanie odtwarzacza przerywa odtwarzanie kolejki. Można też zatrzymać ją po zakończeniu bieżącego nagrania. Brakujący, zmieniony lub wciąż nagrywany plik zatrzymuje kolejkę. W oknie **Rozdziały nagrania** wybierz rozdział według nazwy i czasu rozpoczęcia, a następnie naciśnij Enter.

W bibliotece nagrań wybierz plik i otwórz listę czasów wystąpienia problemów. Naciśnij Enter na wybranej pozycji, aby uruchomić wbudowany odtwarzacz od tego miejsca. Czasy przybliżone są oznaczone. Potrzebny jest dziennik odpowiadający nagraniu.

Program może nagrywać dowolny kanał do pliku, podczas gdy oglądasz coś innego, albo gdy nic nie gra.

- Nagrania > Rozpocznij nagrywanie (Ctrl+Shift+R) nagrywa podświetlony kanał. Naciśnięte ponownie, się zatrzymuje.
- Nagraj w menu kanału robi to samo, a Nagraj we wbudowanym odtwarzaczu (Ctrl+R) nagrywa to, co oglądasz.
- Nagrania > Zatrzymaj nagrywanie zatrzymuje nagrywanie podświetlonego kanału, a Zatrzymaj wszystkie nagrania zatrzymuje wszystkie.
- Nagrania > Otwórz folder nagrań otwiera folder, gdzie zapisywane są pliki.
- Nagrania > Ustaw folder pobierania... wybiera ten folder. Pobieranie powtórek też tam trafia.
- Każde nagranie zapisuje plik dziennika w folderze logs wewnątrz folderu nagrań. Jeśli nagranie kończy się ostrzeżeniem lub błędem, jego komunikat zawiera podsumowanie znalezionych w dzienniku wierszy z ostrzeżeniami, błędami i błędami krytycznymi. Szczegóły znajdziesz w dzienniku. Dziennik kończy się podsumowaniem: ile nagranie miało trwać, ile trwa w rzeczywistości oraz wszystkie ostrzeżenia i błędy pogrupowane według rodzaju, z czasem ich wystąpienia.

Nagrywanie oglądanego programu we wbudowanym odtwarzaczu używa tego samego połączenia z dostawcą, więc działa także przy kontach pozwalających na jeden strumień naraz.

Po zatrzymaniu nagrywania lub zamknięciu aplikacji program daje czas na ukończenie zapisu pliku. Czas zależy od pliku i formatu nagrania.

Nagrania > Monitorowanie miejsca na nagrania sprawdza wolne miejsce co pięć sekund podczas nagrywania. Ostrzeżenie jest domyślnie włączone poniżej 1024 MiB. Automatyczne zatrzymywanie jest początkowo wyłączone; włącz je i wybierz próg, domyślnie 256 MiB, aby program rozpoczął prawidłowe zamykanie plików, zanim dysk się zapełni. Próg ostrzegania nie może być niższy od progu zatrzymania. Nagrania na tym samym dysku otrzymują wspólne ostrzeżenie; przy włączonym zatrzymywaniu wszystkie zostaną zatrzymane. Kontrola nie rezerwuje miejsca ani nie gwarantuje zamknięcia plików na pełnym lub odłączonym dysku.

Nagrania > Biblioteka nagrań pokazuje ukończone pliki z maksymalnie 20 folderów, w tym bieżącego folderu nagrań. Dodaj folder dołącza istniejący folder bez zmiany miejsca zapisu nowych nagrań. Usuń folder z biblioteki pozostawia pliki bez zmian. Bieżącego folderu nagrań nie można usunąć z listy.

Wyszukuj według tytułu, kanału lub daty. Odtwórz / Wznów otwiera plik i proponuje zapisaną pozycję, jeśli jest dostępna. Czas trwania i stan są wyświetlane, gdy są znane; starsze pliki mogą mieć stan Nieznany. Trwające nagrania i pliki otwarte we wbudowanym odtwarzaczu są pomijane. Zmień tytuł zmienia tylko wyświetlany tytuł, zachowując nazwę pliku, pozycję i zakładki. Odśwież ponownie wczytuje listę.

Przenieś do kosza nagrań umieszcza plik w koszu aplikacji wewnątrz jego folderu nagrań i nie zwalnia miejsca. Pokaż usunięte nagrania wyświetla te pliki. Przywróć nagranie przenosi plik do pierwotnego folderu bez nadpisywania istniejących plików. W tym widoku Usuń plik nagrania usuwa go trwale po potwierdzeniu. Usunięcie wpisu z Zaplanowanych nagrań nie usuwa pliku multimedialnego.

Wszystkie foldery nagrań łączy skonfigurowane foldery. Filtruj według stanu i sortuj według daty, tytułu, czasu trwania lub rozmiaru; Malejąco odwraca kolejność. Ctrl+A zaznacza wszystkie widoczne wiersze; wyświetlana jest liczba i łączny rozmiar. Kosz, trwałe usuwanie i przywracanie obsługują wiele plików; odtwarzanie i zmiana tytułu wymagają jednego. Skanowanie i filtrowanie działa w tle; zamknięcie nie przerywa zatwierdzonych operacji.

Biblioteka nagrań > Eksportuj listę do CSV zapisuje przefiltrowaną i posortowaną listę z tytułem, kanałem, datą, czasem trwania, stanem i rozmiarem. Pomija ścieżki i adresy strumieni; chroni tekst przed interpretacją jako formuły arkusza. Przy zamykaniu zapamiętuje folder, wyszukiwanie, filtr i sortowanie. Usunięte nagrania są zawsze ukryte po ponownym otwarciu. Eksport odbywa się tylko na żądanie, bez ponownego skanowania mediów.

W edytorze **Zapisz kolejkę** zachowuje pozostałe nagrania w ustalonej kolejności. W tym samym oknie można wczytać lub usunąć zapisaną kolejkę. Pliki są sprawdzane w chwili rozpoczęcia odtwarzania. W **Powiadomieniach o nagraniach** można wybrać okno dialogowe, komunikat głosowy lub sam wpis w historii. Aby zapisać fragment, dodaj nazwaną zakładkę do lokalnego nagrania, wybierz **Zapisz fragment nagrania** w menu Odtwarzanie i wskaż granice. Obraz i dźwięk zostaną zapisane w nowym pliku MKV w tle.

### Format nagrywania {#recording-formats}

Nagrania > Format nagrywania wybiera, jak nagrania są zapisywane:

- Jakość dostawcy (kopia, MKV): strumień dokładnie taki, jak nadany, ze wszystkimi ścieżkami audio i napisów. Zachowuje wszystko, co dostawca wysyła.
- MP4 kopiuje oryginalny obraz i koduje wszystkie ścieżki audio do AAC z docelową przepływnością 192 kbit/s na ścieżkę. Pomija napisy i teletekst. MKA zachowuje wszystkie ścieżki audio w oryginalnym kodowaniu.
- Ponowne kodowanie x264 (MKV albo MP4): mniejszy, ponownie zakodowany plik. Zużywa znacznie więcej czasu procesora.
- Tylko dźwięk (MP3 V0, FLAC, WAV, AAC M4A albo Opus): tylko dźwięk, przydatne dla radia.

### Zaplanowane nagrania {#scheduled-recordings}

W zaplanowanych nagraniach polecenie **Sprawdź zmiany w przewodniku** szuka audycji na tym samym kanale w przedziale sześciu godzin przed pierwotnym początkiem i po nim. Przed zatwierdzeniem porównaj godziny, marginesy i ewentualne konflikty. Nagrania ręczne i powtarzane o stałej porze zachowują swoje godziny. Możesz włączyć powiadomienia po aktualizacji przewodnika. Wyszukiwanie innej emisji uwzględnia również tę samą godzinę w innym źródle. Jeśli ustawiono limit konta, zobaczysz wymaganą liczbę połączeń i dopuszczalne maksimum.

W menu kontekstowym oczekującego nagrania cyklicznego wybierz Pomiń tylko ten termin. Po zatwierdzeniu usłyszysz, kiedy nastąpi kolejne nagranie. Pominięte, nieudane lub częściowe nagranie możesz pobrać do osobnego pliku, jeśli audycja jest jeszcze w archiwum kanału i dostępne jest połączenie do nagrywania.

Aby nagrać przyszłą audycję, wybierz Zaplanuj nagrywanie na audycji w Pokaż EPG..., Teraz w programie albo w wierszu audycji w wynikach wyszukiwania. Zaplanuj nagrywanie na kanale otwiera jego przewodnik, abyś najpierw wybrał audycję.

Nagrania > Zaplanowane nagrania... wypisuje każde zaplanowane, trwające i zakończone nagranie z czasem, tytułem, kanałem, statusem i formatem.

- Klawisz aplikacji albo Shift+F10 na nagraniu otwiera jego menu: Odśwież, Anuluj i Usuń.
- Menu programów w View EPG i Teraz w programie udostępniają Nagrywaj codziennie, Nagrywaj co tydzień i Nagrywaj serię obok Zaplanuj nagrywanie. Podczas działania aplikacji reguła serialu wyszukuje przyszłe programy o tym samym tytule na danym kanale. Odcinek już zaplanowany, właśnie nagrywany lub pomyślnie nagrany nie jest planowany ponownie; numer, tytuł lub opis odcinka pozwala rozpoznać powtórki.
- Można zaznaczyć więcej niż jedno nagranie; Ctrl+A zaznacza wszystkie wiersze.
- Delete lub Delete na klawiaturze numerycznej prosi o potwierdzenie, a potem usuwa zaznaczone nagrania. Jeśli któreś z nich jeszcze trwa, program najpierw je zatrzymuje.
- Escape zamyka okno.

Zaplanowane nagrania startują same, gdy program działa, także zminimalizowany do zasobnika systemowego. Okno odświeża się samo po otwarciu i za każdym razem, gdy nagranie się zaczyna, kończy lub zostaje anulowane, więc polecenie Odśwież rzadko jest potrzebne.

Nagrania > Limity połączeń dla nagrań przydziela nagraniom od 1 do 64 połączeń na konto dostawcy; 0 oznacza brak dodatkowego limitu. Uwzględnij odtwarzanie i inne urządzenia: ta opcja nie odczytuje rzeczywistego limitu dostawcy. Podczas planowania sprawdzana jest największa liczba jednoczesnych połączeń nagrań tego samego rozpoznanego konta. Przekroczenie wymaga potwierdzenia; bez znanego limitu pojawia się zwykłe ostrzeżenie o nakładaniu terminów. Po wyczerpaniu limitu nowe nagranie zostaje odrzucone, a dotychczasowe trwają dalej. Nagranie z lokalnego bufora odtwarzacza nie zajmuje kolejnego połączenia z dostawcą. Dotychczasowe zabezpieczenia kont z jednym strumieniem nadal obowiązują.

Program pyta przed zamknięciem, jeśli zaplanowane nagrania wciąż czekają na start, bo mogą się zacząć tylko wtedy, gdy program działa. Jeśli mimo to go zamkniesz, oczekujące nagrania się nie zaczną.

Sam niepusty plik nie potwierdza powodzenia nagrania. Przerwane nagrania mają stan Częściowe, a dostępne pliki są zachowywane; celowe zatrzymanie ma stan Zatrzymane przez użytkownika. Nieudane, pominięte lub częściowe odcinki mogą zostać zaplanowane z późniejszej emisji, bez ponawiania tej samej emisji w kółko. Odświeżenie zachowuje zaznaczenie wielu pozycji, a potwierdzenie usuwania podaje ich liczbę także wtedy, gdy zaznaczono tylko część listy.

Jeśli zapis anulowania, usunięcia lub zmiany powtarzania nie powiedzie się, poprzedni harmonogram pozostaje bez zmian i pojawia się błąd. Nieczytelny harmonogram jest kopiowany do osobnego pliku przed zapisem nowych pozycji. Jeśli kopia również się nie powiedzie, zmiany są blokowane dla ochrony oryginału. Przed ponownym uruchomieniem sprawdź miejsce i uprawnienia.

W Windows opcja Nagrania > Zapobiegaj automatycznemu uśpieniu podczas nagrywania jest domyślnie włączona. Aplikacja prosi Windows o pozostanie w stanie czuwania podczas nagrań. Nie utrzymuje włączonego ekranu ani nie blokuje uśpienia wywołanego przez użytkownika, na przykład zamknięciem pokrywy laptopa.

Wybudzaj dla zaplanowanych nagrań (Windows) jest domyślnie wyłączone. Po włączeniu żąda wybudzenia 60 sekund przed rozpoczęciem następnego nagrania, z uwzględnieniem zapasu przed programem. Aplikacja musi pozostać otwarta, a sprzęt i ustawienia zasilania muszą obsługiwać czasomierze wybudzania. Funkcja nie uruchamia wyłączonego komputera. Zmiany i anulowania aktualizują czasomierz; zamknięcie aplikacji go usuwa.

Konflikty nagrań w Zaplanowanych nagraniach pokazują nakładanie się wybranego wpisu, uwzględniając zapas czasu. Szczegóły obejmują kanał, nazwę konta i rzeczywisty przedział. Edytuj godziny otwiera istniejący edytor. Potwierdzenie oferuje te szczegóły i Zaplanuj mimo to. Znany limit zawęża porównanie do tego samego konta; inaczej są to tylko nakładające się terminy, bez założenia limitu dostawcy.

Wybierz dni powtarzania w Planowaniu według czasu albo użyj Zaplanowane nagrania > Powtarzaj w wybrane dni tygodnia dla jednego oczekującego nagrania, które nie jest regułą serialu. Brak wyboru oznacza nagranie jednorazowe. Przy tworzeniu pierwszy początek musi przypadać w wybranym dniu. Kolejne terminy zachowują lokalne godziny programu, przejście przez północ i zapas czasu; nieistniejące przedziały przy zmianie czasu są pomijane. Aplikacja musi działać. Nadal obowiązują limity połączeń.

Z menu kontekstowego zaplanowanego nagrania lub okna konfliktów wybierz Znajdź inną emisję. Wyszukiwanie obejmuje najbliższe 14 dni. Zgodny numer oznacza ten sam odcinek. Sama zgodność tytułu oznacza możliwą powtórkę. Przed zatwierdzeniem sprawdź czas emisji i konflikty. Pozostałe nagrania zachowują swoje terminy.

W menu kontekstowym zaplanowanych nagrań możesz wstrzymać regułę cykliczną lub nagrywanie serialu na okres obejmujący obie wskazane daty. Nagrywanie zostanie wznowione od następnej pasującej emisji. Przerwę można zakończyć wcześniej. Zaznacz kilka nadchodzących nagrań, aby wyeksportować je do jednego pliku .ics z uwzględnieniem dodatkowego czasu przed audycją i po niej. Przy zamykaniu aplikacja pyta o potwierdzenie zatrzymania trwającego nagrania i kończy zapis plików. Przed zatwierdzeniem można sprawdzić termin pierwszego pominiętego nagrania i pierwszego nagrania po przerwie, o ile są już znane.

W zaplanowanych nagraniach naciśnij Ctrl+F, aby filtrować według tytułu lub kanału. Możesz wyświetlić nadchodzące siedem dni, nagrania nieudane i częściowe lub wstrzymane reguły. Wyczyść wyszukiwanie i wybierz Wszystkie, aby wrócić do pełnej listy.

### Margines nagrywania {#schedule-padding}

Audycje rzadko zaczynają się i kończą dokładnie na czas. Nagrania > Margines nagrywania... ustawia, ile minut przed audycją zaczyna się zaplanowane nagranie i ile minut po jej końcu nagrywa dalej. Nagrania ręczne nie są dotknięte. Pobieranie powtórek używa tych samych minut: okno archiwum żądane od dostawcy jest o nie poszerzane, gdy tylko dostawca może je udostępnić, a pobieranie jest ponawiane, gdy plik okaże się krótszy niż program.

W menu kontekstowym oczekującego nagrania wybierz Marginesy tego nagrania. Pierwotne godziny audycji zostaną zachowane. W przypadku nagrania cyklicznego możesz zastosować zmianę także do kolejnych terminów.

### Wyłączanie po nagraniach {#shutdown-after-recordings}

Nagrania > Wyłącz komputer po zakończeniu nagrań wyłącza komputer, gdy każde trwające i zaplanowane nagranie się skończy, przydatne przy nocnym nagraniu.

Nigdy nie działa, gdy coś jeszcze nagrywa albo czeka w harmonogramie. Gdy przyjdzie czas, okno odlicza 60 sekund; focus jest na Anuluj wyłączanie, więc Enter albo Escape je zatrzymują, a Wyłącz teraz nie czeka. Opcja wyłącza się sama po jednym użyciu albo anulowaniu.

## Przesyłanie {#casting}

Przesyłanie wysyła kanał na telewizor albo głośnik w twojej sieci: Chromecast i inne urządzenia Google Cast, głośniki AirPlay, renderery DLNA i UPnP, głośniki Sonos, odtwarzacze Roku i Kodi.

Plik > Przesyłaj do... przeszukuje twoją sieć i wypisuje znalezione urządzenia, każde z jego rodzajem. Wybierz urządzenie i Połącz. Po połączeniu odtwarzanie kanału wysyła go na urządzenie. Głośniki, takie jak AirPlay i Sonos, odtwarzają dźwięk kanału. Ponowne wybranie Przesyłaj do... rozłącza.

Przycisk Przesyłaj we wbudowanym odtwarzaczu, Odtwarzacz > Przesyłaj / Połącz... (Ctrl+Shift+C) i Ctrl+C w odtwarzaczu robią to samo.

Do przesyłania komputer i urządzenie muszą być w tej samej sieci.

## Informacje o koncie {#account-info}

Plik > Informacje o koncie (Ctrl+Shift+A) pokazuje stan twoich kont Xtream Codes i Stalker Portal: czy konto jest aktywne, jego datę wygaśnięcia i pozostałe dni, czy jest próbne, oraz ile połączeń pozwala i ma otwartych. Konta znalezione w adresach playlist też są wypisywane.

Wybierz konto na liście; jego szczegóły pojawiają się w polu tylko do odczytu pod spodem. Odśwież ponownie pyta dostawcę, a Kopiuj szczegóły kładzie szczegóły w schowku. Hasła nigdy nie są pokazywane.

## Opcje {#options}

Menu Opcje zawiera ustawienia programu. Każde jest zapisywane od razu po zmianie.

- Odtwarzacz multimedialny do użycia: zobacz Odtwarzacz multimedialny.
- Preferowana ścieżka audio: zobacz Preferowana ścieżka audio.
- Język: zobacz Język.
- Minimalizuj do zasobnika systemowego: zobacz Zasobnik systemowy.
- Pokaż odtwarzacz po naciśnięciu Enter: włączone, odtwarzanie kanału pokazuje okno wbudowanego odtwarzacza. Wyłączone, odtwarzanie zaczyna się, a focus zostaje na liście kanałów.
- Pokaż adres URL strumienia: dodaje pole Adres URL strumienia za opisem odcinka w oknie głównym.
- Automatycznie sprawdzaj aktualizacje: zobacz Aktualizacje.
- Automatyczne powiadomienia: wybierz Brak, Tylko błędy, Ważne zdarzenia lub Szczegółowy status, aby uzyskać automatyczną informację zwrotną o odtwarzaczu i kanale. To samo menu włącza lub wyłącza osobno trzy rodzaje ogłoszeń: Odtwarzanie, Napisy i Przewodnik.
- Skróty klawiaturowe: zmień kombinację klawiszy polecenia. Skróty powodujące konflikt są odrzucane; uruchom ponownie program po zapisaniu.
- Eksportuj ustawienia i importuj ustawienia: zapisz lub przywróć zaszyfrowaną kopię zapasową list odtwarzania, źródeł przewodników, ulubionych i preferencji. Zachowaj hasło zapasowe; potrzebujesz go, aby przywrócić dane uwierzytelniające dostawcy. Import najpierw wyjaśnia i zapisuje zweryfikowaną zaszyfrowaną kopię odzyskiwania bieżących ustawień pod nowym hasłem utworzonym przez użytkownika, a następnie pyta o istniejące hasło importowanej kopii zapasowej; anulowanie pozostawia ustawienia bez zmian.
- Ustawienia odtwarzania i odświeżania: bufor odtwarzacza, najwyższa jakość strumienia, częstotliwość odświeżania list odtwarzania (domyślnie co trzy godziny) i przewodnika po programach oraz to, czy po uruchomieniu programu odtwarzany jest ostatnio oglądany kanał.

### Język {#language}

Opcje > Język wybiera język programu. Automatycznie podąża za językiem Windows albo pulpitu i używa angielskiego, gdy nie ma dla niego tłumaczenia. Zmiana wchodzi w całości po ponownym uruchomieniu programu.

Program jest dostępny po angielsku, hiszpańsku, arabsku, portugalsku brazylijskim, francusku, niemiecku, rosyjsku, turecku, włosku, polsku, hindi, chińsku uproszczonym, japońsku, węgiersku i ukraińsku. Poprawki i nowe języki są mile widziane; zobacz Uzyskiwanie pomocy.

### Zasobnik systemowy {#system-tray}

Gdy Opcje > Minimalizuj do zasobnika systemowego jest włączone, zamknięcie albo zminimalizowanie okna głównego ukrywa je w obszarze powiadomień zamiast kończyć program, więc zaplanowane nagrania trwają dalej. Aktywuj ikonę zasobnika, aby przywrócić okno. Jego menu ma też Przywróć, Sterowanie odtwarzaczem, Zatrzymaj nagranie(a) gdy coś nagrywa, oraz Zakończ. Zakończ używa tego samego potwierdzenia co zamknięcie okna: każde oczekujące nagranie jest podane z zaplanowaną godziną lokalną, więc możesz anulować zamknięcie, zamiast przypadkiem je pominąć.

Aby całkiem zakończyć program, użyj Plik > Zakończ (Ctrl+Q).

## Aktualizacje {#updates}

Pod Windows program może aktualizować się sam. Pomoc > Sprawdź aktualizacje... szuka teraz nowej wersji, a Opcje > Automatycznie sprawdzaj aktualizacje sprawdza w tle od czasu do czasu.

Gdy dostępna jest aktualizacja, program przedstawia nowości i pyta, czy ją zainstalować. Pobrany plik jest sprawdzany, zanim cokolwiek zostanie zainstalowane. Od tej chwili przez cały czas na ekranie pozostaje jedno okno aktualizacji: mówi, co dzieje się na każdym etapie, udostępnia przycisk Anuluj podczas pobierania, pozostaje widoczne, gdy program się zamyka i aktualizacja jest instalowana, oraz informuje, gdy nowa wersja została uruchomiona. Ustawienia, ulubione i nagrania są zachowywane.

Pod Linuksem zainstaluj raczej nowy pakiet na starym.

Pomoc > Co nowego pokazuje zmiany w każdej wersji, od najnowszej. Nagłówki sekcji są zawsze w Twoim języku. Informacje o trzech najnowszych wersjach są wyświetlane w Twoim języku po przetłumaczeniu, co może nastąpić chwilę po wydaniu; do tego czasu, a także dla starszych wersji, są po angielsku.

## Rozwiązywanie problemów {#troubleshooting}

- Pomoc > Otwórz folder dzienników otwiera folder z plikami dziennika programu, łącznie z dziennikiem importów przewodnika i jednym dziennikiem na nagranie.
- Pomoc > Kopiuj dziennik i informacje diagnostyczne kopiuje raport z wersją programu, twoim systemem i świeżymi liniami dziennika do schowka, gotowy do wklejenia do zgłoszenia błędu. Zawiera twoje adresy strumieni, w których może być login dostawcy; przejrzyj go przed publicznym udostępnieniem.

Częste problemy:

- Kanał się nie odtwarza: wielu dostawców pozwala na jeden strumień na konto naraz. Zatrzymaj inne odtwarzanie, nagrania albo pobieranie tego samego konta i spróbuj ponownie.
- Kanał nie ma przewodnika: sprawdź, czy jedno z twoich źródeł EPG go obejmuje, i zaimportuj przewodnik ponownie.
- Odtwarzanie się tnie: wbudowany odtwarzacz sam reguluje swój bufor. Możesz podnieść internal_player_buffer_seconds i internal_player_max_buffer_seconds w iptvclient.conf dla cierpliwszego bufora.
- Powtórki mówią, że audycja nie jest dostępna: pewnie jest starsza niż archiwum dostawcy.

## Skróty klawiszowe {#keyboard-shortcuts}

Wszędzie:

- F1: pomoc o tym, czego używasz.

Okno główne:

- Ctrl+M: Menedżer playlist.
- Ctrl+E: Menedżer EPG.
- Ctrl+I: Importuj EPG do bazy danych.
- Ctrl+W: Teraz w programie.
- Ctrl+Shift+A: Informacje o koncie.
- Ctrl+D: dodanie wybranego kanału do ulubionych albo usunięcie.
- Delete: usunięcie wybranego kanału z ulubionych, w kategorii Ulubione.
- Ctrl+Shift+R: rozpoczęcie albo zatrzymanie nagrywania wybranego kanału.
- Ctrl+Shift+D: pokazanie okien pobierania powtórek.
- Ctrl+Shift+J: pokazanie wbudowanego odtwarzacza.
- Ctrl+0: powrót do poprzedniego kanału. Ctrl+H: wybierz ostatnio oglądany kanał. Ctrl+G: wprowadź numer kanału.
- Ctrl+Page Down i Ctrl+Page Up: następny i poprzedni kanał na liście.
- Ctrl+Shift+I: ogłaszaj, co jest odtwarzane teraz i w następnej kolejności, łącznie ze stanem nagrania.
- Ctrl+Shift+P: odtwarzanie albo wstrzymanie wbudowanego odtwarzacza.
- Ctrl+Shift+S: zatrzymanie wbudowanego odtwarzacza.
- Ctrl+Shift+C: przesyłanie albo łączenie.
- Ctrl+Góra i Ctrl+Dół: głośność wbudowanego odtwarzacza.
- Enter: odtworzenie wybranego kanału.
- Klawisz aplikacji albo Shift+F10: menu kanału.
- Ctrl+Q: zakończenie.

Wbudowany odtwarzacz:

- Spacja: naciśnięcie przycisku z fokusem, na przykład Wstrzymaj.
- Ctrl+P: odtwarzanie albo wstrzymanie.
- Ctrl+S: zatrzymanie.
- Ctrl+R: nagrywanie.
- S: Cykliczne ścieżki napisów. I: Ogłoś, co jest odtwarzane. Shift+S: odczytuj napisy. C: odczytaj bieżący napis. Page Up i Page Down: wcześniejsze i późniejsze napisy.
- N i P: następny i poprzedni kanał. Shift+I: informacje o strumieniu.
- Góra i Dół: głośność skokami po 2%; z Ctrl, skoki po 5%.
- A: następna ścieżka audio.
- D: urządzenie wyjścia audio.
- Ctrl+C: przesyłanie.
- F11: pełny ekran; Escape z niego wychodzi.
- Ctrl+W: ukrycie odtwarzacza.
- Ctrl+Q: zamknięcie odtwarzacza.

Listy źródeł w Menedżerze playlist i Menedżerze EPG:

- F2: zmiana nazwy.
- Delete: usuwanie.
- Ctrl+E: edytuj.

## Uzyskiwanie pomocy {#support}

Pytania, zgłoszenia błędów i nowości o wydaniach:

- Grupa Telegram SerrebiProjects: https://t.me/SerrebiProjects
- Zgłoszenia błędów i sugestie na GitHubie: https://github.com/serrebidev/Accessible-IPTV-Client/issues

Pomoc > O programie... pokazuje używaną wersję i linkuje obie. Przy zgłaszaniu problemu Pomoc > Kopiuj dziennik i informacje diagnostyczne daje szczegóły potrzebne do namierzenia go. Pomoc > Zgłoś problem na GitHubie pyta o tytuł i opis, a potem otwiera stronę nowego zgłoszenia na GitHubie z oboma polami i wersją programu; zaloguj się i naciśnij „Create”.

Jeśli przeglądarka nie otworzy zgłoszenia, spróbuj ponownie lub skopiuj tytuł i opis przyciskiem „Kopiuj zgłoszenie”.

## Narzędzia osobiste {#personal-tools}

Na nazwanej liście ulubionych zaznacz niedostępny kanał i wybierz Przypisz ponownie niedostępny kanał. Wyszukaj kanał zastępczy i zatwierdź wybór. Pozycja na liście zostanie zachowana.

Pozostaw aplikację otwartą, aby działały zaplanowane nagrania, przypomnienia i powiadomienia zapisanych wyszukiwań. Przypomnienia i powiadomienia wyszukiwań nie wybudzają komputera. Nagrania mogą żądać wybudzenia w Windows po włączeniu opcji opisanej w Zaplanowanych nagraniach.

- Nagrania > Zaplanuj według godziny działa bez przewodnika. Podaj czas lokalny jako RRRR-MM-DD GG:MM; przy zmianie czasu wybierz właściwe wystąpienie. Edytuj godziny zmienia oczekujące nagranie lub koniec trwającego. Potwierdź konflikty połączeń zgodnie z sekcją Zaplanowane nagrania; maksymalna długość to siedem dni.
- Podczas odtwarzania na żądanie Ctrl+Left/Right przesuwa o 10 sekund, Ctrl+Shift+Left/Right o 60 sekund, Ctrl+T otwiera wybór czasu, a T odczytuje czas miniony, całkowity i pozostały. Skróty można zmieniać. Strumień musi obsługiwać przewijanie i mieć znaną długość; odtwarzanie na żywo pozostaje bez zmian.
- Widok > Listy ulubionych zarządza maksymalnie 50 nazwanymi listami po 2000 kanałów, niezależnymi od dotychczasowych ulubionych. Wybierz kanał przed otwarciem okna, aby go dodać. Przenieś w górę/dół lub Ctrl+Up/Down zmienia kolejność. Brakujące kanały pozostają na liście, ale można je odtworzyć dopiero po odzyskaniu dostępności.
- Widok > Zapisane wyszukiwania audycji przechowuje do 30 wyszukiwań tytułów lub opisów dla wszystkich kanałów, wybranego kanału lub kopii kanałów listy ulubionych. Po imporcie przewodnika i co 15 minut przeszukuje następne 14 dni. Do 500 wyników na wyszukiwanie; zawęź zbyt szerokie zapytania. Ustawienia ogłoszeń sterują nowymi wynikami. Z wyników można tworzyć przypomnienia lub nagrania.
- Zaszyfrowany eksport zawiera też harmonogramy, przypomnienia i historię wyszukiwań, bez plików multimedialnych. Import pokazuje liczbę zastępowanych wpisów i zamyka aplikację; otwórz ją ponownie. Najpierw zakończ nagrania i pobieranie. Minione lub wcześniej rozpoczęte nagrania nie uruchomią się ponownie. Starsze kopie zastępują tylko ustawienia i zachowują lokalne harmonogramy i przypomnienia. Przed importem zweryfikowana zaszyfrowana kopia odzyskiwania bieżących ustawień jest zapisywana pod własnym nowym hasłem; dopiero wtedy wybierasz kopię zapasową i wprowadzasz jej istniejące hasło. Puste lub niezgodne hasła można poprawić i spróbować ponownie albo anulować bez zmiany ustawień.

Widok > Historia powiadomień przechowuje ostatnich 200 powiadomień dodanych do kolejki w bieżącej sesji. Wybierz wpis, aby przeczytać Szczegóły; Odśwież aktualizuje listę, a Kopiuj szczegóły kopiuje tekst. Rozpoznawalne dane logowania w adresach URL i odpowiednich wierszach są maskowane w historii i kopiowanym tekście. Nie gwarantuje to braku prywatnych danych w dowolnej wiadomości. Wyczyść historię wymaga potwierdzenia. Historia znika po zamknięciu aplikacji; istniejące pliki dziennika pozostają niezmienione.

Zapisywanie przypomnień i historii wyszukiwania, szyfrowanie kopii oraz operacje na ich plikach działają w tle. Błąd zapisu zachowuje poprzednie dane. Wpisy z nieprawidłowym stanem są pomijane po zachowaniu oryginalnego pliku; jeśli to się nie uda, zmiany są blokowane. Indeks nagrań ma wspólny limit rozmiaru przy odczycie i zapisie; zbyt duży zamiennik nie nadpisuje starego indeksu.
