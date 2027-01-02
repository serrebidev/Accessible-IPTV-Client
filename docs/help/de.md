<!--
Accessible-IPTV-Client-Benutzerhandbuch, Deutsch. Die englische Referenz
befindet sich in docs/help/en.md. Hinweis für Übersetzer: Die
{#topic ID}-Anker unverändert lassen; nur den Überschriftentext übersetzen.
Ein noch nicht übersetzter Abschnitt kann einfach weggelassen werden; F1
öffnet dann den englischen Abschnitt.
-->

# Accessible IPTV Client Benutzerhandbuch {#user-guide}

Der Accessible IPTV Client spielt Live-TV, Radio und Video on Demand von IPTV-Anbietern ab. Er ist für Tastatur und Screenreader wie NVDA, JAWS, Narrator und Orca gebaut, und er bewältigt sehr große Wiedergabelisten und Programmzeitschriften.

Dieses Handbuch erklärt jeden Teil des Programms. Drücken Sie an einer beliebigen Stelle F1, um es an dem Abschnitt zu öffnen, der zu dem gehört, was Sie gerade benutzen.

## Dieses Handbuch benutzen {#using-help}

Das Handbuchfenster hat vier Teile, in Tab-Reihenfolge:

- Themen: die Liste der Abschnitte. Das Bewegen mit den Pfeiltasten verschiebt den Handbuchtext zu diesem Abschnitt. Mit Enter gelangen Sie direkt in den Text.
- Handbuchtext: das ganze Handbuch als ein schreibgeschütztes Dokument. Lesen Sie es mit den Pfeiltasten oder mit der Alles-vorlesen-Funktion Ihres Screenreaders; Text markieren und kopieren funktioniert wie in jedem Dokument.
- Suchen: geben Sie ein Wort ein und drücken Sie Enter, um zur nächsten Stelle zu springen, an der es vorkommt.
- Schließen.

Tasten im Handbuchfenster:

- Ctrl+F: zum Suchfeld wechseln.
- F3: den nächsten Treffer finden. Shift+F3: den vorherigen Treffer finden.
- F1: zurück zu diesem Abschnitt.
- Escape: das Handbuch schließen und dorthin zurückkehren, wo Sie waren.

F1 ist kontextsensitiv. Auf einem Menüpunkt, in einem Dialog, im integrierten Player oder auf einem Steuerelement des Hauptfensters öffnet es das Handbuch an dem Abschnitt zu diesem Element. Wo noch kein Abschnitt geschrieben wurde, öffnet das Handbuch seinen Anfang. Hilfe > Benutzerhandbuch öffnet es immer am Anfang.

Das Handbuch ist Teil des Programms und funktioniert daher ohne Internetverbindung. Es erscheint in der Oberflächensprache des Programms, wenn eine Übersetzung existiert, sonst auf Englisch.

## Erste Schritte {#getting-started}

1. Öffnen Sie Datei > Wiedergabelisten-Manager (Ctrl+M) und fügen Sie Ihren Anbieter hinzu: eine M3U-Wiedergabelistendatei oder -adresse, ein Xtream-Codes-Konto oder ein Stalker-Portal-Konto. Wählen Sie OK. Die Sender laden im Hintergrund.
2. Wenn Ihr Anbieter eine Adresse für die Programmzeitschrift (EPG) liefert, tragen Sie sie unter Datei > EPG-Manager (Ctrl+E) ein. Xtream-Codes-Konten können das für Sie übernehmen.
3. Importieren Sie die Zeitschrift mit Datei > EPG in Datenbank importieren (Ctrl+I). Das läuft im Hintergrund und meldet sich, wenn es fertig ist.
4. Wählen Sie eine Kategorie, wählen Sie einen Sender und drücken Sie Enter, um ihn abzuspielen.

Ihre Wiedergabelisten, Zeitschriftenquellen und Einstellungen bleiben zwischen Sitzungen erhalten; dies muss also nur einmal erledigt werden.

## Das Hauptfenster {#main-window}

Im Hauptfenster blättern Sie durch die Sender und spielen sie ab. Tab wandert in dieser Reihenfolge durch die Steuerelemente, Shift+Tab geht zurück:

1. Wiedergabelistenansicht: welche Wiedergabeliste durchgeblättert wird.
2. Kategorien: die Sendergruppen.
3. Suchen: filtert die Senderliste.
4. Sender: die Sender der gewählten Kategorie bzw. die Suchtreffer.
5. Folgenbeschreibung: was gerade auf dem markierten Sender läuft.
6. Stream-URL: die Adresse des markierten Senders, nur sichtbar, wenn Optionen > Stream-URL anzeigen eingeschaltet ist.

Nach dem letzten Steuerelement springt Tab zum ersten zurück.

Unter Linux liegen die Menüs, die dieses Handbuch beschreibt, unter der Menü-Schaltfläche oben im Fenster.

### Wiedergabelistenansicht {#playlist-view}

Wenn Sie mehr als eine Wiedergabeliste haben, wählt die Liste Wiedergabelistenansicht, was Kategorien und Sender zeigen: Alle Wiedergabelisten oder eine einzelne. Ihre Auswahl wird gemerkt.

### Kategorien {#categories}

Die Kategorieliste enthält die Sendergruppen Ihrer Wiedergabelisten. Ihre ersten Zeilen sind Alle Sender und - sobald Sie welche hinzugefügt haben - Favoriten. Jede Zeile nennt, wie viele Sender sie enthält.

- Pfeil auf und ab bewegen sich durch die Kategorien, ohne die Senderliste zu ändern; Sie können sie also erst einmal anhören.
- Enter öffnet die markierte Kategorie und springt zur Senderliste.
- Tab öffnet die markierte Kategorie und springt zum Suchfeld.
- Pfeil links und rechts klappen eine Kategorie mit Untergruppen zu bzw. auf.

Auf einer Kategorie bietet die Anwendungstaste oder Shift+F10 Ausblenden und Kategorien auswählen. Eine ausgeblendete Kategorie fehlt in der Kategorieliste, in Alle Sender und bei der Suche; ihre Lieblingssender bleiben in den Favoriten. Ansicht > Kategorien auswählen listet jede Kategorie mit einem Kontrollkästchen auf, sodass Sie viele auf einmal aus- oder einblenden können. Live-Sender und Video-on-Demand haben jeweils ihre eigene Liste.

### Suchen {#search}

Geben Sie den Sendernamen oder einen Teil davon ein und drücken Sie Eingabe oder Tab. Leeren Sie das Suchfeld und drücken Sie Eingabe, um die ganze Kategorie wieder anzuzeigen. Aktuelle Sendungen finden Sie nach Titel mit Strg+W im Filterfeld.

### Die Senderliste {#channel-list}

Die Senderliste zeigt die Sender der gewählten Kategorie oder Suche.

- Enter spielt den markierten Sender ab.
- Die Anwendungstaste, Shift+F10 oder ein Rechtsklick öffnet das Menü des Senders: Wiedergeben, Zu Favoriten hinzufügen bzw. Aus Favoriten entfernen, Aufnehmen bzw. Aufnahme stoppen, Aufnahme planen, EPG anzeigen…, sowie Nachholen bei Sendern mit Archiv.
- Ctrl+D fügt den Sender zu den Favoriten hinzu bzw. entfernt ihn. In der Kategorie Favoriten entfernt ihn die Entf-Taste.
- Ctrl+Shift+R startet die Aufnahme des Senders; noch einmal gedrückt, stoppt sie.
- Strg+G fragt nach einer Kanalnummer und spielt den passenden Kanal ab. Strg+0 kehrt zum vorherigen Kanal zurück und Strg+H öffnet „Zuletzt angesehen“.
- Strg+Umschalt+I kündigt den aktuellen Sender, die Programmzeiten, das nächste Programm und den Aufnahmestatus an, ohne den Fokus zu verschieben.

Favoritensender sind mit „(Favorit)“ markiert, und jede Zeile nennt auch die Sendung, die gerade läuft, wenn die Zeitschrift sie führt. Wenn eine Suche auch Sendungen fand, nennen ihre Zeilen die Sendung und den Sender, auf dem sie läuft.

Strg+Bild ab und Strg+Bild auf spielen den nächsten und den vorherigen Sender der angezeigten Liste. Ansicht > Sender sortieren ordnet die Liste nach der Wiedergabeliste, dem Namen oder der Sendernummer oder stellt die neuesten Filme und Serien an den Anfang.

### Folgenbeschreibung und Stream-URL {#episode-description}

Tab von der Senderliste gelangt zur Folgenbeschreibung: die Sendung, die gerade auf dem markierten Sender läuft, mit Zeiten und Beschreibung, und was danach kommt. Shift+Tab springt direkt zurück zur Senderliste. Der Text folgt dem markierten Sender.

Wenn Optionen > Stream-URL anzeigen eingeschaltet ist, folgt das Stream-URL-Feld einen Tab später. Es zeigt die Adresse des Senders, was bei Fehlermeldungen helfen kann. Die meisten lassen es ausgeschaltet.

## Favoriten {#favorites}

Die Favoriten halten die Sender, die Sie am häufigsten ansehen, an einem Ort. Drücken Sie Ctrl+D auf einem Sender, benutzen Sie sein Menü oder Ansicht > Zu Favoriten hinzufügen. Favoriten erscheinen in der Kategorie Favoriten nahe dem Anfang der Kategorieliste; Ansicht > Zu den Favoriten wechseln führt Sie dorthin.

Um einen Favoriten zu entfernen, drücken Sie erneut Ctrl+D auf ihm oder Entf in der Kategorie Favoriten.

Favoriten werden nach Anbieter und Sender gespeichert, nicht nach Stream-Adresse, und überstehen so eine Aktualisierung der Wiedergabeliste. Über Ihr Konto wird nichts dabei gespeichert.

Unter „Ansicht“ > „Zuletzt angesehen“ werden die von Ihnen abgespielten Kanäle aufgelistet. „Ansicht“ > „Vorheriger Kanal“ (Strg+0) wechselt zurück zu dem Kanal, den Sie zuvor gesehen haben.

Unter Favoritenlisten können Sie eine einzelne Liste in ihrer Reihenfolge ohne Streamadressen und Zugangsdaten exportieren. Importieren Sie sie auf dem anderen Rechner unter einem neuen Namen. Prüfen Sie die Zuordnung und wählen Sie bei mehreren Treffern den lokalen Sender aus. Offene Einträge behalten ihren Platz und lassen sich später zuordnen.

## Video-on-Demand {#video-on-demand}

Ansicht > Video-on-Demand (Filme && Serien) schaltet die Kategorieliste von Live-Sendern auf die Filme und Serien Ihres Anbieters um. Kategorien heißen Movies oder Series, gefolgt von der Anbieterkategorie. Die Wahl einer Serie listet ihre Folgen in Staffel- und Folgenreihenfolge. Drücken Sie Enter, um einen Film oder eine Folge abzuspielen.

Ansicht > Live-TV && Nachholen schaltet auf Live-Sender zurück. Das Suchfeld leert sich beim Wechsel.

Video-on-Demand funktioniert am besten mit Xtream-Codes-Konten, die ihr Angebot korrekt beschreiben. Bei reinen M3U-Wiedergabelisten erkennt das Programm Filme und Serien an ihren Gruppennamen und Folgennummern.

Player > Nächste Folge automatisch abspielen ist standardmäßig aus. Nach einem regulär beendeten Serienteil beginnt bei aktivierter Option ein Countdown von zehn Sekunden zur nächsten eindeutig erkannten Folge. Jetzt abspielen startet sofort; Abbrechen oder Escape beendet den Vorgang. Manuelles Stoppen und vorzeitige Wiedergabefehler lösen ihn nicht aus. Änderungen an Wiedergabe oder Wiedergabeliste verwerfen veraltete Fortsetzungen. Ohne eindeutige nächste Folge endet die Wiedergabe.

Wiedergabe > Vorherige Episode (Strg+BildAuf) und Nächste Episode (Strg+BildAb) wechseln innerhalb der aktuellen Serie. Die Tastenkürzel sind anpassbar. Während der Suche läuft die Wiedergabe weiter. Fehlende oder mehrdeutige Episoden bewirken keinen Wechsel. Eine neue Wiedergabe- oder Wiedergabelistenanforderung verwirft das Suchergebnis.

Weitersehen bietet eine Typauswahl für Video auf Abruf oder Aufnahmen. Lokale Positionen werden getrennt gespeichert. Die Prüfung sucht im Hintergrund nur in eingerichteten Aufnahmeordnern und verlangt passenden Pfad und passende Dateimerkmale. Fehlende oder ersetzte Dateien werden nicht abgespielt. Entfernen und Leeren betrifft nur den gewählten Typ.

Alle Filme und Serien am Anfang der Kategorieliste enthält den gesamten Katalog, sodass eine Suche dort alle Kategorien erfasst. Strg+D fügt einen Film oder eine Serie zu den Favoriten hinzu, die dann als Kategorie erscheinen. Die Anwendungstaste auf einem Titel bietet außerdem Herunterladen, das den Film oder die Folge bei Ihren Aufnahmen speichert, und Details, das Handlung, Besetzung, Genre und Bewertung vorliest, sofern der Anbieter sie hat.

## Wiedergabelisten-Manager {#playlist-manager}

Datei > Wiedergabelisten-Manager (Ctrl+M) listet Ihre Wiedergabelistenquellen auf. Er öffnet mit dem Fokus auf der Liste.

- Datei hinzufügen: eine M3U- oder M3U8-Wiedergabeliste auf Ihrem Computer.
- URL hinzufügen: die Internetadresse einer M3U-Wiedergabeliste.
- Xtream Codes hinzufügen: ein Xtream-Codes-Konto.
- Stalker Portal hinzufügen: ein Stalker-Portal-Konto (MAG).

Auf einer Quelle in der Liste öffnet die Anwendungstaste oder Shift+F10 ihr Menü: URL kopieren, Umbenennen (F2) und Löschen (Entf). Ein Name, den Sie einer Quelle geben, ist nur ein Etikett; er ändert die Quelle nicht.

Aktualisieren (F5) im selben Menü lädt diese Wiedergabeliste erneut herunter, lädt die Sender neu und sagt an, wenn es fertig ist. Eine neue Wiedergabeliste muss zuerst mit OK gespeichert werden. Wiedergabelisten werden außerdem bei jedem Programmstart und alle drei Stunden aktualisiert. Nur die markierte Wiedergabeliste wird aktualisiert; die anderen behalten ihre Sender. Um alle Wiedergabelisten zu aktualisieren, drücken Sie zuerst Strg+A in der Liste.

Wählen Sie OK, um Ihre Änderungen zu behalten, oder Abbrechen, um sie zu verwerfen. Nach OK laden die Sender neu.

Bearbeiten (Strg+E) im selben Menü ändert die Adresse einer Quelle oder die Daten eines Kontos. Ein bearbeitetes Konto behält seine Favoriten und ausgeblendeten Kategorien.

### Xtream-Codes-Konten {#xtream-codes}

Ein Xtream-Codes-Konto braucht die Serveradresse, Ihren Benutzernamen und Ihr Passwort, die Ihr Anbieter Ihnen gibt. Der Name ist Ihr eigenes Etikett für das Konto. Lassen Sie „XMLTV-URL automatisch hinzufügen“ angehakt, damit die Programmzeitschrift des Anbieters gleichzeitig in den EPG-Manager kommt.

Xtream-Codes-Konten geben Ihnen außerdem Video-on-Demand, wo angeboten, Nachholen, und den Kontostand unter Datei > Kontoinformationen.

### Stalker-Portal-Konten {#stalker-portal}

Ein Stalker-Portal-Konto braucht die Portaladresse und die MAC-Adresse, die Ihr Anbieter für Sie registriert hat. Manche Portale wollen zusätzlich Benutzername und Passwort. „MAC zufällig generieren“ erfindet eine neue MAC-Adresse, was nur nützlich ist, wenn der Anbieter Sie eine wählen lässt. „Versuchen, das XMLTV des Anbieters hinzuzufügen“ übernimmt die Zeitschrift des Portals, wenn es eine hat.

## Programmzeitschrift (EPG) {#epg}

Die Programmzeitschrift, das EPG, sagt Ihnen, was auf jedem Sender jetzt und später läuft. Sie stammt aus XMLTV-Dateien, die Ihr Anbieter oder eine andere Quelle veröffentlicht. Das Programm importiert sie in eine lokale Datenbank und benutzt sie für die Folgenbeschreibung, Jetzt im Programm, EPG anzeigen…, Nachholen-Listen und Suchen.

Über Ansicht > Programmführer zuordnen wählen Sie den Eintrag im Programmführer für den markierten Live-Sender. Suchen Sie nach Namen oder Kennung, wählen Sie einen Eintrag und bestätigen Sie mit OK. Automatische Zuordnung verwenden entfernt die manuelle Zuordnung. Die Auswahl wird für jede Wiedergabeliste beziehungsweise jeden Anbieter getrennt gespeichert und für Programmtitel, Programmführer, Suche und geplante Aufnahmen verwendet. Fehlt die gewählte Kennung nach einem Import, bleiben die Programmdaten aus, bis Sie die Zuordnung korrigieren oder die automatische Zuordnung wiederherstellen.

### EPG-Manager {#epg-manager}

Datei > EPG-Manager (Ctrl+E) listet Ihre Zeitschriftenquellen auf.

- Datei hinzufügen: eine XMLTV-Datei auf Ihrem Computer (.xml oder .xml.gz).
- URL hinzufügen: die Internetadresse einer XMLTV-Zeitschrift.

Auch den EPG verwenden, auf den jede Wiedergabeliste verweist: Viele Wiedergabelisten nennen in ihrer ersten Zeile ihren eigenen EPG. Solange dieses Kästchen aktiviert ist (Standard), werden diese EPGs zusammen mit den obigen Quellen importiert, und ein bereits hinzugefügter EPG wird nicht doppelt importiert.

Die Anwendungstaste oder Shift+F10 auf einer Quelle öffnet ihr Menü: URL kopieren, Umbenennen (F2) und Löschen (Entf). Wählen Sie OK, um Ihre Änderungen zu behalten.

Bearbeiten (Strg+E) ändert die Adresse einer Programmzeitschrift. Sind deren Zeiten um einen festen Betrag falsch, verschiebt Optionen > Zeitverschiebung der Programmzeitschrift sie um die eingegebenen Minuten nach vorn oder hinten und importiert die Programmzeitschriften dann erneut.

### Die Zeitschrift importieren {#import-epg}

Datei > EPG in Datenbank importieren (Ctrl+I) lädt jede Zeitschriftenquelle herunter und füllt die Zeitschriftendatenbank. Es läuft im Hintergrund; Sie können weiter ansehen und blättern, und eine Nachricht meldet sich, wenn es fertig ist. Große Zeitschriften können mehrere Minuten dauern.

Die Zeitschrift wird auch von Zeit zu Zeit automatisch und lautlos aufgefrischt. Sender werden über ihre Zeitschriftenkennung und ihre Namen zugeordnet, einschließlich der üblichen Länder- und Qualitätsvarianten in Sendernamen.

Wenn eine importierte Zeitschrift bei einem Sender nicht erscheint, prüfen Sie, ob eine Ihrer Quellen ihn abdeckt, und importieren Sie erneut. Der Import schreibt ein ausführliches Protokoll; siehe Fehlerbehebung.

### Jetzt im Programm {#whats-on-now}

Geben Sie in der Programmübersicht nach Uhrzeit das lokale Datum und die Uhrzeit ein. Wählen Sie alle Sender, Favoriten oder eine benannte Liste und dann „Sendungen anzeigen“. Jede Zeile nennt Sender, Titel, Beginn und Ende. Für die gewählte Sendung können Sie eine Aufnahme oder Erinnerung einrichten.

Datei > Jetzt im Programm (Ctrl+W) listet jede Sendung, die gerade über alle Sender läuft, in der Form „Sendung - Sender“.

- Tippen von Buchstaben springt zur ersten Sendung, die damit beginnt.
- Tab wechselt zum Filterfeld; dort getippt engt die Liste auf passende Sendungen oder Sender ein.
- Enter oder die Wiedergeben-Schaltfläche spielt den Sender ab.
- Aufnahme planen, oder das Menü der Sendung, plant ihre Aufnahme.
- Escape schließt das Fenster.

Wählen Sie im zeitbezogenen Programmführer eine Sendung und dann Sendungsdetails. Sie können Beschreibung, Folgentitel und Folgennummer lesen, sofern diese vorliegen. Escape führt zur ausgewählten Zeile zurück.

### Senderzeitschrift (EPG anzeigen) {#channel-epg}

EPG anzeigen…, im Menü eines Senders, listet die Sendungen dieses Senders von der laufenden bis so weit, wie die Zeitschrift reicht. Die laufende Sendung steht zuerst.

- Tab wechselt zwischen der Liste und der Beschreibung der markierten Sendung.
- Die Anwendungstaste oder Shift+F10 auf einer Sendung bietet Aufnahme planen an.
- Escape schließt das Fenster.

Eine Programmerinnerung bietet In 5 Minuten erneut erinnern sowie vor Sendungsbeginn Bei Sendungsbeginn erinnern. Die Verschiebung wird gespeichert und übersteht einen Neustart; sie muss vor Sendungsende liegen. Schließen bestätigt die Meldung. Die Anwendung muss laufen; Erinnerungen wecken den Computer nicht.

In Kalender exportieren im Kontextmenü einer Sendung oder bei einer ausgewählten Erinnerung speichert eine .ics-Datei. Sie enthält Titel, Sender sowie Beginn und Ende in UTC, damit der Kalender seine eigene Ortszeit anzeigen kann. Der Export plant weder eine Aufnahme noch ein Aufwecken und startet keine Wiedergabe.

Unter Programmerinnerungen lassen sich mit „Programmänderungen prüfen“ alte und neue Sendezeiten vergleichen. Bestätigen Sie die gewünschte Änderung. Bei einer verschobenen Erinnerung können Sie deren Abstand zum neuen Beginn beibehalten oder die übliche Vorlaufzeit verwenden. Das Kontrollkästchen aktiviert Hinweise nach Programmaktualisierungen.

## Nachholen {#catch-up}

Sender, die ein Archiv führen, lassen Sie Sendungen ansehen, die schon gelaufen sind. Solche Sender haben Nachholen in ihrem Menü in der Senderliste. Es öffnet das Nachholen-Fenster des Senders, das seine vergangenen Sendungen mit Datum und Uhrzeit auflistet.

- Pfeil auf und ab bewegen sich durch die Sendungen.
- Enter spielt die markierte Sendung ab.
- Die Anwendungstaste oder Shift+F10 öffnet ihr Menü: Öffnen, um sie abzuspielen, und Herunterladen, um sie als Datei zu speichern.
- Tab wechselt zur Beschreibung der Sendung und zurück.
- Escape schließt das Fenster.

Wenn Sie den integrierten Player nach einer nachgeholten Sendung schließen, kehren Sie zur Nachholen-Liste an derselben Sendung zurück.

Wie weit zurück Sie gehen können, hängt von Ihrem Anbieter ab, meist einige Tage.

### Nachholen-Downloads {#catch-up-downloads}

Herunterladen speichert eine nachgeholte Sendung in Ihren Download-Ordner (siehe Aufnahmen), benannt nach Sender und Ausstrahlungszeit der Sendung. Jeder Download hat sein eigenes Fenster mit Fortschritt, verstrichener Zeit, verbleibender Zeit und bisheriger Größe, alles in einem schreibgeschützten Feld.

- Escape oder das Schließen des Fensters versteckt es; der Download läuft weiter.
- Ansicht > Downloads anzeigen (Ctrl+Shift+D) holt die Downloadfenster zurück.
- Abbrechen stoppt den Download nach einer Rückfrage. Ein abgebrochener Download kann nicht fortgesetzt werden.

Schlägt ein Download fehl, sagt das Fenster warum und versucht es automatisch noch ein paar Mal, wenn das Problem vorübergehend sein kann. Viele Anbieter erlauben nur einen Stream zurzeit; stoppen Sie andere Wiedergaben desselben Kontos, wenn ein Download abgelehnt wird.

## Integrierter Player {#built-in-player}

Der integrierte Player spielt Sender innerhalb des Programms ab. Er öffnet sich, wenn Sie einen Sender abspielen, es sei denn, Optionen > Player bei Eingabetaste anzeigen ist ausgeschaltet; dann startet die Wiedergabe ohne Fenster.

Der integrierte Player spielt über VLC, daher muss VLC auf Ihrem Computer installiert sein; das Programm enthält VLC selbst nicht. Fehlt VLC, sagt Ihnen das Abspielen eines Senders Bescheid, statt still zu scheitern: Installieren Sie VLC 3.0 oder neuer und versuchen Sie es erneut.

Seine Steuerelemente in Tab-Reihenfolge: Wiedergabe/Pause, Stopp, Aufnehmen, Übertragen, Vollbild, der Lautstärkeregler und Tonspur wählen.

Tasten im Player:

- Leertaste: drückt die fokussierte Schaltfläche, bei Wiedergabe/Pause also Pause und Weiter.
- Ctrl+P: wiedergeben oder pausieren.
- Ctrl+S: stoppen.
- Ctrl+R: aufnehmen, was Sie ansehen, und diese Aufnahme stoppen.
- Pfeil auf und ab: Lautstärke in 2%-Schritten. Ctrl+Pfeil auf/ab: 5%-Schritte.
- A: nächste Tonspur.
- S: nächster Untertiteltrack, einschließlich Aus. Mit „Wiedergabe“ > „Untertitel“ können Sie einen Titel auswählen oder eine externe Untertiteldatei laden.
- Umschalt+S: Untertitel vorlesen ein oder aus.
- C: den aktuellen Untertitel vorlesen, oder den zuletzt angezeigten.
- Bild auf und Bild ab: durch die bereits angezeigten Untertitel zurückgehen und wieder vor bis zum neuesten.
- I: Ansage des aktuellen Senders, der Programmzeiten, des nächsten Programms und des Aufnahmestatus.
- D: das Audioausgabegerät wählen.
- Ctrl+C: an ein Gerät übertragen.
- F11: Vollbild an oder aus. Escape verlässt den Vollbildmodus.
- Ctrl+W: das Playerfenster ausblenden; die Wiedergabe läuft weiter.
- Ctrl+Q: den Player schließen und die Wiedergabe stoppen.

Dieselben Befehle liegen im Wiedergabe-Menü des Players. Der Player verbindet sich von selbst neu, wenn ein Live-Stream abreißt, und behält die gewählte Tonspur.

Stummschaltung ein/aus schaltet nur den integrierten Player stumm; Wiedergabe und Aufnahme laufen weiter. Die Standardtasten sind Strg+Umschalt+M im Hauptfenster und M im Player. Beide lassen sich in den Tastenkürzeleinstellungen ändern. Die Stummschaltung bleibt bei Senderwechseln und erneuten Verbindungen erhalten. Player > Lautstärke für jeden Sender speichern ist zunächst ausgeschaltet und merkt sich bei Aktivierung Ihre Lautstärkeauswahl getrennt nach Wiedergabeliste oder Anbieter. Sender ohne gespeicherten Wert verwenden die allgemeine Playerlautstärke. Die Lautstärke des Screenreaders bleibt unverändert.

Im Wiedergabemenü des integrierten Players speichert Benanntes Lesezeichen hinzufügen die aktuelle Position in Abrufmedien oder lokalen Aufnahmen. Die Wiedergabe muss suchbar und ihre Dauer bekannt sein. Benannte Lesezeichen zeigt die Einträge des aktuellen Inhalts: Eingabe oder Zum Lesezeichen springen wechselt zur Position; Umbenennen und Löschen bearbeiten den gewählten Eintrag. Namen müssen innerhalb eines Inhalts eindeutig sein. Insgesamt sind bis zu 1000 Lesezeichen möglich, unabhängig von der automatischen Fortsetzungsposition.

Bei aktivem lokalem Puffer speichert Wiedergabe > Die letzten Minuten speichern einen Ausschnitt als neue MPEG-TS-Datei. Geben Sie die Dauer in Sekunden und einen neuen Dateinamen an. Der Ausschnitt beginnt am Anfang eines vollständigen Segments und dadurch gegebenenfalls etwas früher. Sie können den Export abbrechen.

N und P spielen den nächsten und den vorherigen Sender der Liste im Hauptfenster. Umschalt+I öffnet Streaminformationen mit der Bildgröße, den Video- und Audioformaten und dem Puffer. Im Menü Wiedergabe korrigiert Tonverzögerung einen Ton, der dem Bild im aktuellen Stream vorauseilt oder nachhinkt, und Bildformat ändert ein gestrecktes oder gestauchtes Bild, bis Sie den Player schließen.

### Tonspuren {#audio-tracks}

Sender können mehrere Tonspuren mitführen, etwa andere Sprachen oder Audiodeskription. Drücken Sie A für die nächste Spur, benutzen Sie Wiedergabe > Audiospur, oder Tab zu Tonspur wählen, die immer die laufende Spur nennt.

Eine gewählte Spur wird pro Sender gemerkt und kommt beim nächsten Mal wieder. Zum automatischen Wählen siehe Bevorzugte Audiospur.

### Untertitel vorlesen {#subtitle-speech}

Wählen Sie beim Abspielen einer lokalen MKV-Aufnahme im Menü **Wiedergabe** die Option **Eingebettete Untertitelspur vorlesen** und die gewünschte Sprache. Bei eingeschaltetem Vorlesen erklingt der Text synchron zur Aufnahme. Der aktuelle und der vorherige Untertitel lassen sich auch einzeln vorlesen. Bildbasierte Spuren sind gekennzeichnet. Ein Wechsel der Untertitelquelle oder das Beenden der Wiedergabe beendet das Vorlesen dieser Spur.

Untertiteltext erscheint im Video, wenn der Stream ihn liefert. Wiedergabe > Untertiteldatei laden akzeptiert eine externe Untertiteldatei. Schalten Sie Wiedergabe > Untertitel vorlesen (Umschalt+S) ein, dann liest die ausgewählte Stimme jeden Untertitel einer geladenen SRT, ASS, SSA- oder WebVTT-Datei vor, sobald er erscheint, auch bei ausgeblendetem Player-Fenster. Der aktuelle Untertitel steht außerdem als Text am Ende der Player-Steuerelemente. Im integrierten Player können Untertitel aus dem Stream selbst noch nicht vorgelesen werden.

Wiedergabe > Aktuellen Untertitel vorlesen (C) liest den Untertitel auf dem Bildschirm vor, oder den zuletzt angezeigten, wenn gerade keiner zu sehen ist. Wiedergabe > Vorheriger Untertitel (Bild auf) und Nächster Untertitel (Bild ab) bewegen sich durch die bereits angezeigten Untertitel, sodass Sie eine verpasste Zeile noch einmal hören. Sie lesen nie der Wiedergabe voraus und funktionieren, egal ob Untertitel vorlesen ein- oder ausgeschaltet ist. Unter Windows lässt sich die Anwendungsstimme unter Optionen > Untertitelsprache > Sprechgeschwindigkeit der Anwendungsstimme… von -10 bis 10 einstellen; 0 ist normal. Wiedergabegeschwindigkeit und Screenreader bleiben unverändert.

Wiedergabe > Untertitelzeitversatz (Strg+Umschalt+T) verschiebt Untertitel um höchstens zehn Minuten in beide Richtungen. Die Eingabe erfolgt in Millisekunden mit 500-ms-Schritten; positive Werte verzögern Anzeige und Vorlesen von Untertiteldateien. Zurücksetzen stellt null ein, Abbrechen behält den bisherigen Wert. Neue Medien setzen die Anpassung zurück. Wiedergabe- und Screenreader-Geschwindigkeit bleiben unverändert.

Bei einer lokalen Aufnahme können Sie im Wiedergabemenü den gesamten Text einer geladenen Untertiteldatei oder eingebetteten Textspur durchsuchen. Geben Sie den Suchtext ein und springen Sie mit Eingabe zum ausgewählten Treffer. Die Wiedergabegeschwindigkeit lässt sich zwischen 0,75× und 2× einstellen. Mit „Normale Geschwindigkeit“ kehren Sie zu 1× zurück.

Im Menü Wiedergabe exportiert **Untertiteltranskript speichern** die geladene Textspur mit Zeitmarken. Markieren Sie in den Suchergebnissen einzelne Zeilen und wählen Sie **Ausgewählte Untertitel speichern**. Wählen Sie zum Springen eine einzige Zeile und drücken Sie die Eingabetaste.

### Audioausgabegerät {#audio-output-device}

Wiedergabe > Audioausgabegerät… (D) wählt die Lautsprecher oder Kopfhörer, die der Player benutzt, etwa um TV-Ton von Ihrem Screenreader fernzuhalten. Systemstandard folgt dem Windows-Standardgerät. Die Wahl wird gemerkt.


### Equalizer {#equalizer}

Im Player-Fenster öffnen Sie Wiedergabe > Equalizer, um den Klang des eingebauten Players zu formen. Tabben Sie durch die Steuerelemente: einen Schalter Equalizer aktivieren, eine Voreinstellung (Flach, Bassverstärkung, Höhenverstärkung, Stimmklarheit, Klassik, Rock, Pop, Dance, Sanft und Kopfhörer), einen Vorverstärkungsregler und zehn Bandregler von 60 Hz bis 16 kHz. Die Pfeiltasten verstellen den fokussierten Regler um ein Dezibel, von -20 bis +20, und jeder Regler sagt sein Band und seinen Wert an. Änderungen sind sofort zu hören; die Wahl einer Voreinstellung schaltet den Equalizer ein, und das Verstellen eines Reglers macht die Voreinstellung zu Benutzerdefiniert. Zurücksetzen stellt jeden Regler auf null. OK speichert Ihre Einstellungen; Abbrechen oder Escape stellt die Einstellungen wieder her, mit denen der Dialog geöffnet wurde. Ihre Einstellungen werden zwischen Sitzungen gemerkt und gelten für jeden Kanal, den der eingebaute Player spielt. Externe Player behalten ihre eigenen Klangeinstellungen, der Equalizer verändert also nicht, was sie spielen.

### Den Player aus dem Hauptfenster steuern {#player-from-main-window}

Das Player-Menü im Hauptfenster steuert den integrierten Player, ohne zu ihm zu wechseln:

- Integrierten Player anzeigen: Ctrl+Shift+J.
- Wiedergabe/Pause: Ctrl+Shift+P.
- Stopp: Ctrl+Shift+S.
- Übertragen / Verbinden…: Ctrl+Shift+C.
- Ctrl+Pfeil auf und Ctrl+Pfeil ab ändern die Lautstärke.

## Medienplayer {#media-player}

Optionen > Zu verwendender Medienplayer wählt, was Ihre Sender abspielt: der Integrierte Player oder ein externer Player wie VLC, MPC, MPC-BE, MPV, PotPlayer, Kodi oder SMPlayer. Benutzerdefinierter Player… lässt Sie jedes andere Programm über seine Datei wählen.

Aufnahme, Nachholen-Downloads und Übertragen funktionieren bei jedem Player gleich. Die Tonspur-Funktionen und die in diesem Handbuch beschriebenen Playertasten gehören zum integrierten Player.

## Bevorzugte Audiospur {#preferred-audio-track}

Optionen > Bevorzugte Audiospur lässt den integrierten Player selbst eine Tonspur wählen.

- „Audiodeskriptionsspur bevorzugen, wenn der Sender eine anbietet“ wählt überall Audiodeskription, wo sie angeboten wird. Es erkennt die Namen, die Anbieter tatsächlich in mehreren Sprachen benutzen, etwa audio description, AD, Audiodeskription und Hörfilm, sowie das Kennzeichen, das Rundfunkanstalten auf solche Spuren setzen.
- Das Textfeld nimmt Spurnamen oder Sprachen auf, meistgewünschte zuerst, durch Kommata getrennt, zum Beispiel: audio description, German. Leer gelassen, bleibt es bei der Spur, mit der ein Sender startet.

Eine von Hand gewählte Spur wird pro Sender gemerkt und hat beim nächsten Ansehen Vorrang vor diesen Regeln. Die zuletzt irgendwo gewählte Spur gilt für Sender, für die Sie nie eine gewählt haben.

Aufnahmen folgen derselben Wahl. Eine reine Audioaufnahme behält die eine Spur, die Sie gehört hätten; eine Videoaufnahme behält alle Spuren und markiert jene als Standard.

## Aufnahmen {#recordings}

Markieren Sie in der Aufnahmebibliothek eine oder mehrere Aufnahmen und fügen Sie sie der Wiedergabewarteschlange hinzu. Öffnen Sie die Warteschlange, um die Reihenfolge zu prüfen. Mit Strg+Pfeil nach oben oder unten verschieben Sie einen Eintrag, mit Entf entfernen Sie ihn. Jede Aufnahme beginnt am Anfang. Stopp im Player hält die Folge sofort an. Sie können auch nach der aktuellen Aufnahme anhalten. Bei einer fehlenden, geänderten oder noch laufenden Aufnahme hält die Warteschlange an. Unter **Wiedergabe > Kapitel der Aufnahme** können Sie ein Kapitel anhand von Titel und Startzeit auswählen und mit Eingabe anspringen.

Wählen Sie in der Aufnahmebibliothek eine Datei und öffnen Sie die Zeitpunkte der Aufnahmeprobleme. Drücken Sie auf einer Meldung die Eingabetaste, um den internen Player an dieser Stelle zu starten. Geschätzte Zeitpunkte sind gekennzeichnet. Ein zugehöriges Aufnahmeprotokoll ist erforderlich.

Das Programm kann jeden Sender in eine Datei aufnehmen, während Sie etwas anderes ansehen oder gar nichts läuft.

- Aufnahmen > Aufnahme starten (Ctrl+Shift+R) nimmt den markierten Sender auf. Noch einmal gedrückt, stoppt sie.
- Aufnehmen im Menü eines Senders tut dasselbe; Aufnehmen im integrierten Player (Ctrl+R) nimmt auf, was Sie ansehen.
- Aufnahmen > Aufnahme stoppen stoppt die Aufnahme des markierten Senders, Alle Aufnahmen stoppen stoppt alle.
- Aufnahmen > Aufnahmeordner öffnen öffnet den Ordner, in dem die Dateien landen.
- Aufnahmen > Download-Ordner festlegen… wählt diesen Ordner. Nachholen-Downloads landen ebenfalls dort.
- Jede Aufnahme schreibt eine Protokolldatei in den Ordner logs im Aufnahmeordner. Endet eine Aufnahme mit einer Warnung oder einem Fehler, enthält ihre Meldung eine Zusammenfassung der im Protokoll gefundenen Warnungs-, Fehler- und Schwerwiegender-Fehler-Zeilen. Die Einzelheiten stehen im Protokoll. Am Ende des Protokolls steht eine Zusammenfassung: wie lang die Aufnahme werden sollte, wie lang sie geworden ist, und alle Warnungen und Fehler nach Art gruppiert, mit den Zeitpunkten, zu denen sie auftraten.

Das Aufnehmen des laufenden Programms im integrierten Player benutzt dieselbe Verbindung zum Anbieter und funktioniert daher auch bei Konten, die nur einen Stream zurzeit erlauben.

Beim Stoppen einer Aufnahme oder beim Beenden erhält die Aufnahme Zeit, um die Datei fertig zu schreiben. Die Frist hängt von der Datei und dem Aufnahmeformat ab.

Aufnahmen > Speicherplatzüberwachung für Aufnahmen prüft den freien Speicherplatz während der Aufnahme alle fünf Sekunden. Die Warnung ist standardmäßig unter 1024 MiB aktiviert. Das automatische Beenden ist zunächst ausgeschaltet. Aktivieren Sie es und legen Sie einen Schwellenwert fest, zunächst 256 MiB, damit Dateien vor dem vollständigen Füllen des Laufwerks kontrolliert abgeschlossen werden. Der Warnschwellenwert darf nicht niedriger liegen. Aufnahmen auf demselben Laufwerk erhalten eine gemeinsame Warnung; bei aktiviertem Beenden werden alle betroffenen Aufnahmen gestoppt. Die Prüfung reserviert keinen Speicherplatz und garantiert keinen erfolgreichen Dateiabschluss auf einem vollen oder getrennten Laufwerk.

Aufnahmen > Aufnahmebibliothek zeigt abgeschlossene Dateien aus bis zu 20 Ordnern einschließlich des aktuellen Aufnahmeordners. Ordner hinzufügen nimmt einen vorhandenen Ordner auf, ändert aber nicht das Speicherziel neuer Aufnahmen. Ordner aus Bibliothek entfernen lässt die Dateien unverändert. Der aktuelle Aufnahmeordner kann nicht entfernt werden.

Suchen Sie nach Titel, Sender oder Datum. Wiedergeben / Fortsetzen öffnet die Datei und bietet gegebenenfalls die gespeicherte Position an. Dauer und Abschlussstatus erscheinen, soweit bekannt; ältere Dateien können Unbekannt anzeigen. Laufende Aufnahmen und im integrierten Player geöffnete Dateien werden ausgelassen. Titel umbenennen ändert nur den angezeigten Titel; Dateiname, Wiedergabeposition und Lesezeichen bleiben erhalten. Aktualisieren liest die Liste neu ein.

In den Aufnahme-Papierkorb verschieben verschiebt die Datei in den Papierkorb der Anwendung innerhalb ihres Aufnahmeordners und gibt keinen Speicherplatz frei. Gelöschte Aufnahmen anzeigen zeigt diese Dateien. Aufnahme wiederherstellen bringt sie ohne Überschreiben vorhandener Dateien in den ursprünglichen Ordner zurück. Aufnahmedatei löschen entfernt sie in dieser Ansicht nach Bestätigung endgültig. Das Löschen eines Eintrags aus Geplante Aufnahmen löscht die Mediendatei nicht.

Alle Aufnahmeordner zeigt die eingerichteten Ordner gemeinsam. Filtern Sie nach Status und sortieren Sie nach Datum, Titel, Dauer oder Dateigröße; Absteigend kehrt die Reihenfolge um. Strg+A markiert alle sichtbaren Zeilen; Anzahl und Gesamtgröße erscheinen. Papierkorb, endgültiges Löschen und Wiederherstellen unterstützen Mehrfachauswahl. Wiedergabe und Umbenennen benötigen eine Aufnahme. Scannen und Filtern laufen im Hintergrund; bestätigte Dateiaktionen werden beim Schließen fortgesetzt.

Aufnahmebibliothek > Liste als CSV exportieren speichert die aktuell gefilterte und sortierte Liste mit Titel, Sender, Datum, Dauer, Status und Größe. Dateipfade und Stream-URLs sind ausgeschlossen; Formelpräfixe in Text werden geschützt. Beim Schließen merkt sich die Bibliothek Ordner, Suche, Statusfilter und Sortierung. Gelöschte Aufnahmen ist beim erneuten Öffnen immer ausgeschaltet. Exporte erfolgen nur auf Anforderung, ohne Medien erneut einzulesen.

Im Warteschlangeneditor speichert **Warteschlange speichern** die verbleibenden Aufnahmen in ihrer Reihenfolge. Laden oder löschen Sie eine gespeicherte Warteschlange im selben Fenster. Beim Abspielen werden die Dateien einzeln geprüft. Unter **Aufnahmebenachrichtigungen** können Sie erfolgreiche Starts und Abschlüsse als Dialog, Ansage oder nur im Verlauf erhalten. Für einen Ausschnitt setzen Sie in einer lokalen Aufnahme ein benanntes Lesezeichen. Wählen Sie **Aufnahmeausschnitt speichern** im Menü Wiedergabe und die beiden Grenzen. Bild und Ton werden im Hintergrund in einer neuen MKV-Datei gespeichert.

### Aufnahmeformat {#recording-formats}

Aufnahmen > Aufnahmeformat wählt, wie Aufnahmen gespeichert werden:

- Anbieterqualität (Kopie, MKV): der Stream genau wie ausgestrahlt, mit allen Audio- und Untertitel-Spuren. Behält alles, was der Anbieter sendet.
- MP4 kopiert das Originalvideo und kodiert alle Tonspuren mit einer Zielbitrate von je 192 kbit/s als AAC. Untertitel und Teletext entfallen. MKA übernimmt alle Tonspuren in ihrer Originalkodierung.
- x264-Neucodierung (MKV oder MP4): eine kleinere, neu kodierte Datei. Braucht viel mehr Prozessorzeit.
- Nur Audio (MP3 V0, FLAC, WAV, AAC M4A oder Opus): nur der Ton, nützlich für Radio.

### Geplante Aufnahmen {#scheduled-recordings}

In den geplanten Aufnahmen prüft **Programmänderungen prüfen** die Sendungen auf demselben Kanal bis zu sechs Stunden vor und nach der ursprünglichen Startzeit. Vergleichen Sie die Zeiten, den Vor- und Nachlauf sowie mögliche Konflikte, bevor Sie eine Änderung bestätigen. Manuelle und nach Uhrzeit wiederkehrende Aufnahmen behalten ihre Zeiten. Benachrichtigungen nach einer Aktualisierung des Programmführers lassen sich hier einschalten. Die Suche nach einer anderen Ausstrahlung bietet auch denselben Termin aus einer anderen Quelle an und zeigt bei einem festgelegten Kontolimit den Bedarf und die erlaubte Zahl der Verbindungen.

Bei einer anstehenden wiederkehrenden Aufnahme wählen Sie im Kontextmenü „Diesen Termin überspringen“. Nach der Bestätigung erscheint der nächste Termin. Eine verpasste, fehlgeschlagene oder unvollständige Aufnahme können Sie aus dem Senderarchiv als separate Datei nachholen, sofern die Sendung noch verfügbar und eine Aufnahmeverbindung frei ist.

Um eine künftige Sendung aufzunehmen, wählen Sie Aufnahme planen auf einer Sendung in EPG anzeigen…, Jetzt im Programm oder einer Sendungszeile in den Suchtreffern. Aufnahme planen auf einem Sender öffnet seine Zeitschrift, damit Sie zuerst die Sendung wählen.

Aufnahmen > Geplante Aufnahmen… listet jede geplante, laufende und fertige Aufnahme mit Zeit, Titel, Sender, Status und Format.

- Die Anwendungstaste oder Shift+F10 auf einer Aufnahme öffnet ihr Menü: Aktualisieren, Abbrechen und Löschen.
- Die Programmmenüs in View EPG und Jetzt im Programm bieten neben Aufnahme planen auch Täglich aufnehmen, Wöchentlich aufnehmen und Serie aufnehmen. Solange die Anwendung läuft, sucht eine Serienregel nach künftigen Sendungen desselben Titels auf diesem Sender. Bereits geplante, laufende oder erfolgreich aufgenommene Folgen werden nicht erneut geplant; Folgenummer, Folgentitel oder Beschreibung dienen zum Erkennen von Wiederholungen.
- Es lassen sich mehrere Aufnahmen markieren; Ctrl+A markiert alle Zeilen.
- Entf oder Entf auf dem Ziffernblock fragt nach und entfernt dann die markierten Aufnahmen. Laufen davon noch welche, stoppt das Programm sie zuerst.
- Escape schließt das Fenster.

Geplante Aufnahmen starten von selbst, während das Programm läuft, auch wenn es in den Infobereich minimiert ist. Das Fenster aktualisiert sich von selbst, wenn Sie es öffnen und wann immer eine Aufnahme beginnt, endet oder abgebrochen wird; der Befehl Aktualisieren ist daher selten nötig.

Aufnahmen > Verbindungslimits für Aufnahmen legt pro Anbieterkonto 1–64 Verbindungen für Aufnahmen fest; 0 bedeutet kein zusätzliches Limit. Berücksichtigen Sie Wiedergabe und andere Geräte; das tatsächliche Anbieterlimit wird nicht ermittelt. Beim Planen zählt die höchste gleichzeitige Verbindungszahl der Aufnahmen desselben bekannten Kontos. Eine Überschreitung erfordert Bestätigung; ohne bekanntes Budget erscheint die übliche Überschneidungswarnung. Bei ausgeschöpftem Budget wird eine neue Aufnahme abgelehnt, bestehende laufen weiter. Eine Aufnahme aus dem lokalen Playerpuffer zählt nicht als zusätzliche Anbieterverbindung. Vorhandene Schutzregeln für Konten mit nur einem Stream gelten weiterhin.

Das Programm fragt vor dem Schließen nach, solange geplante Aufnahmen noch auf ihren Start warten, denn sie können nur starten, während das Programm läuft. Schließen Sie es trotzdem, starten die wartenden Aufnahmen nicht.

Eine nicht leere Datei allein beweist keine erfolgreiche Aufnahme. Unterbrochene Aufnahmen werden als Unvollständig gekennzeichnet; die vorhandenen Dateien bleiben erhalten. Absichtlich beendete Aufnahmen erhalten den Status Vom Benutzer beendet. Fehlgeschlagene, verpasste oder unvollständige Folgen können bei einer späteren Ausstrahlung erneut eingeplant werden, ohne dieselbe Ausstrahlung immer wieder zu versuchen. Beim Aktualisieren bleibt die Mehrfachauswahl erhalten. Auch wenn nur ein Teil der Einträge ausgewählt ist, nennt die Löschbestätigung die Anzahl.

Scheitert das Speichern einer Stornierung, Löschung oder Wiederholungsänderung, bleibt der bisherige Aufnahmeplan erhalten und eine Fehlermeldung erscheint. Ein unlesbarer Plan wird vor neuen Speicherungen separat gesichert. Scheitert auch die Sicherung, werden Änderungen zum Schutz des Originals gesperrt. Prüfen Sie Speicherplatz und Dateiberechtigungen vor dem Neustart.

Unter Windows ist Aufnahmen > Automatischen Ruhezustand während der Aufnahme verhindern standardmäßig aktiviert. Die Anwendung fordert Windows auf, während Aufnahmen wach zu bleiben. Sie hält den Bildschirm nicht eingeschaltet und verhindert keinen vom Benutzer ausgelösten Energiesparzustand, etwa beim Schließen des Laptopdeckels.

Für geplante Aufnahmen aufwecken (Windows) ist standardmäßig aus. Aktiviert fordert es einen Weckzeitgeber 60 Sekunden vor dem nächsten Aufnahmestart einschließlich Vorlauf an. Die Anwendung muss geöffnet bleiben; Hardware und Windows-Energieeinstellungen müssen Weckzeitgeber unterstützen. Ein heruntergefahrener Computer wird nicht gestartet. Planänderungen und Stornierungen aktualisieren den Zeitgeber; beim Beenden wird er entfernt.

Aufnahmekonflikte in Geplante Aufnahmen zeigt Überschneidungen des ausgewählten Eintrags einschließlich Vor- und Nachlauf. Die Details nennen Kanal, Kontoname und Aufnahmezeitraum. Zeiten bearbeiten öffnet den vorhandenen Editor. Die Konfliktbestätigung bietet diese Details und Trotzdem planen. Bei bekanntem Aufnahmebudget wird nur dasselbe Konto verglichen; andernfalls werden zeitliche Überschneidungen ohne behauptetes Anbieterlimit gezeigt.

Wählen Sie die Wiederholungstage unter Nach Zeit planen oder für eine einzelne ausstehende Aufnahme unter Geplante Aufnahmen > An ausgewählten Wochentagen wiederholen. Serienregeln sind ausgeschlossen. Ohne Auswahl erfolgt eine einmalige Aufnahme; bei einer neuen Aufnahme muss der erste Start auf einen gewählten Tag fallen. Weitere Termine behalten die lokalen Sendezeiten einschließlich Mitternachtswechsel und Vor-/Nachlauf. Bei der Zeitumstellung nicht existierende Zeitfenster werden übersprungen. Die Anwendung muss geöffnet bleiben; Verbindungslimits gelten weiterhin.

Wählen Sie im Kontextmenü einer geplanten Aufnahme oder im Konfliktdialog Weitere Ausstrahlung suchen. Die Suche umfasst 14 Tage. Eine übereinstimmende Folgennummer kennzeichnet dieselbe Folge, ein übereinstimmender Titel eine mögliche Wiederholung. Prüfen Sie Termin und Konflikte und bestätigen Sie die Änderung. Weitere Termine bleiben erhalten.

Im Kontextmenü der geplanten Aufnahmen können Sie eine Aufnahme- oder Serienregel für einen Zeitraum pausieren. Beide angegebenen Tage zählen mit. Danach wird bei der nächsten passenden Sendung wieder aufgenommen. Die Pause lässt sich vorzeitig aufheben. Mehrere ausgewählte künftige Aufnahmen können mit Vor- und Nachlauf in eine einzige .ics-Datei exportiert werden. Beim regulären Beenden fragt die Anwendung vor dem Stoppen einer Aufnahme nach und schließt die Dateien ab. Vor der Bestätigung werden der erste ausgesetzte und der nächste Aufnahmetermin nach der Pause angezeigt, sofern sie bekannt sind.

Drücken Sie in Geplante Aufnahmen Strg+F, um nach Titel oder Sender zu filtern. Wählen Sie in der Ansicht entweder die nächsten sieben Tage, fehlgeschlagene und unvollständige Aufnahmen oder pausierte Regeln. Löschen Sie den Suchtext und wählen Sie Alle, um alles anzuzeigen.

### Zeitpuffer für Aufnahmen {#schedule-padding}

Sendungen beginnen und enden selten genau auf die Minute. Aufnahmen > Zeitpuffer für Aufnahmen… legt fest, wie viele Minuten vor einer Sendung eine geplante Aufnahme beginnt und wie viele Minuten nach ihrem Ende sie weiterläuft. Manuelle Aufnahmen sind nicht betroffen. Nachholen-Downloads verwenden dieselben Minuten: Das beim Anbieter angeforderte Archivfenster wird um sie erweitert, wann immer der Anbieter es liefern kann, und der Download wird wiederholt, wenn die Datei kürzer als die Sendung ankommt.

Wählen Sie im Kontextmenü einer geplanten Aufnahme Vor- und Nachlauf für diese Aufnahme. Die Programmzeiten bleiben erhalten. Bei wiederkehrenden Aufnahmen können Sie die Änderung auch für künftige Termine übernehmen.

### Herunterfahren nach Aufnahmen {#shutdown-after-recordings}

Aufnahmen > Computer herunterfahren, wenn die Aufnahmen fertig sind schaltet den Computer aus, sobald jede laufende und geplante Aufnahme fertig ist - nützlich für eine nächtliche Aufnahme.

Es greift nie, während noch etwas aufgenommen wird oder wartet. Ist es so weit, zählt ein Fenster 60 Sekunden herunter; der Fokus liegt auf Herunterfahren abbrechen, also stoppen Enter oder Escape es, und Jetzt herunterfahren wartet nicht. Die Option schaltet sich nach einmaliger Benutzung oder einem Abbruch selbst aus.

## Übertragen {#casting}

Übertragen schickt einen Sender an ein Fernsehgerät oder einen Lautsprecher in Ihrem Netz: Chromecast und andere Google-Cast-Geräte, AirPlay-Lautsprecher, DLNA- und UPnP-Renderer, Sonos-Lautsprecher, Roku-Player und Kodi.

Datei > Übertragen an… durchsucht Ihr Netz und listet die gefundenen Geräte, jeweils gefolgt von ihrer Art. Wählen Sie ein Gerät und Verbinden. Nach dem Verbinden schickt das Abspielen eines Senders ihn an das Gerät. Lautsprecher wie AirPlay und Sonos geben den Ton des Senders wieder. Erneutes Übertragen an… trennt.

Die Übertragen-Schaltfläche im integrierten Player, Player > Übertragen / Verbinden… (Ctrl+Shift+C) und Ctrl+C im Player tun dasselbe.

Für das Übertragen müssen Computer und Gerät im selben Netz sein.

## Kontoinformationen {#account-info}

Datei > Kontoinformationen (Ctrl+Shift+A) zeigt den Stand Ihrer Xtream-Codes- und Stalker-Portal-Konten: ob das Konto aktiv ist, sein Ablaufdatum und die verbleibenden Tage, ob es ein Testkonto ist, und wie viele Verbindungen es erlaubt und offen hat. In Wiedergabelistenadressen gefundene Konten werden ebenfalls aufgelistet.

Wählen Sie ein Konto in der Liste; seine Einzelheiten erscheinen im schreibgeschützten Feld darunter. Aktualisieren fragt den Anbieter erneut, Details kopieren legt die Einzelheiten auf die Zwischenablage. Passwörter werden nie gezeigt.

## Optionen {#options}

Das Optionen-Menü enthält die Einstellungen des Programms. Jede wird gespeichert, sobald Sie sie ändern.

- Zu verwendender Medienplayer: siehe Medienplayer.
- Bevorzugte Audiospur: siehe Bevorzugte Audiospur.
- Sprache: siehe Sprache.
- In den Infobereich minimieren: siehe Infobereich.
- Player bei Eingabetaste anzeigen: eingeschaltet zeigt das Abspielen eines Senders das Playerfenster. Ausgeschaltet startet die Wiedergabe und der Fokus bleibt in der Senderliste.
- Stream-URL anzeigen: fügt das Stream-URL-Feld hinter der Folgenbeschreibung im Hauptfenster ein.
- Automatisch nach Updates suchen: siehe Updates.
- Automatische Ankündigungen: Wählen Sie „Keine“, „Nur Fehler“, „Wichtige Ereignisse“ oder „Detaillierter Status“ für automatisches Spieler- und Kanal-Feedback. Dasselbe Menü schaltet drei Arten von Ankündigungen getrennt ein oder aus: Wiedergabe, Untertitel und Programmführer.
- Tastaturkürzel: Ändern Sie die Tastenkombination eines Befehls. Widersprüchliche Verknüpfungen werden abgelehnt; Starten Sie das Programm nach dem Speichern neu.
- Exporteinstellungen und Importeinstellungen: Speichern oder wiederherstellen Sie eine verschlüsselte Sicherung von Wiedergabelisten, Guide-Quellen, Favoriten und Präferenzen. Behalten Sie das Backup-Passwort; Sie benötigen es, um die Anmeldeinformationen des Anbieters wiederherzustellen. Der Import erklärt und speichert zuerst eine überprüfte verschlüsselte Wiederherstellungskopie Ihrer aktuellen Einstellungen unter einem neuen Passwort, das Sie erstellen, und fragt dann nach dem vorhandenen Passwort der zu importierenden Sicherung; Abbrechen lässt Ihre Einstellungen unverändert.
- Einstellungen für Wiedergabe und Aktualisierung: der Puffer des Players, die höchste Streamqualität, wie oft Wiedergabelisten (standardmäßig alle drei Stunden) und die Programmzeitschrift aktualisiert werden und ob beim Programmstart der zuletzt gesehene Sender läuft.

### Sprache {#language}

Optionen > Sprache wählt die Programmsprache. Automatisch folgt Ihrer Windows- bzw. Desktop-Sprache und benutzt Englisch, wenn es dafür keine Übersetzung gibt. Die Änderung greift vollständig nach einem Neustart des Programms.

Das Programm gibt es auf Englisch, Spanisch, Arabisch, Brasilianisches Portugiesisch, Französisch, Deutsch, Russisch, Türkisch, Italienisch, Polnisch, Hindi, vereinfachtem Chinesisch, Japanisch, Ungarisch und Ukrainisch. Korrekturen und neue Sprachen sind willkommen; siehe Hilfe holen.

### Infobereich {#system-tray}

Wenn Optionen > In den Infobereich minimieren eingeschaltet ist, versteckt das Schließen oder Minimieren des Hauptfensters es im Benachrichtigungsbereich, statt das Programm zu beenden; so laufen geplante Aufnahmen weiter. Aktivieren Sie das Symbol im Infobereich, um das Fenster zurückzuholen. Sein Menü hat auch Wiederherstellen, Player-Steuerung, während einer Aufnahme Aufnahme(n) stoppen, sowie Beenden. Beenden verwendet dieselbe Rückfrage wie das Schließen des Fensters: Jede wartende Aufnahme wird mit ihrer geplanten Ortszeit genannt, damit Sie das Beenden abbrechen können, statt sie versehentlich auszulassen.

Um das Programm ganz zu beenden, benutzen Sie Datei > Beenden (Ctrl+Q).

## Updates {#updates}

Unter Windows kann sich das Programm selbst aktualisieren. Hilfe > Nach Updates suchen… sucht jetzt nach einer neuen Version, Optionen > Automatisch nach Updates suchen prüft von Zeit zu Zeit im Hintergrund.

Wenn ein Update verfügbar ist, werden Ihnen die Neuerungen genannt und Sie werden gefragt, ob es installiert werden soll. Der Download wird geprüft, bevor etwas installiert wird. Danach bleibt ein einziges Update-Fenster für den gesamten Vorgang auf dem Bildschirm: Es nennt jeden Schritt, bietet während des Downloads Abbrechen an, bleibt sichtbar, während das Programm geschlossen und das Update installiert wird, und meldet, wenn die neue Version gestartet ist. Ihre Einstellungen, Favoriten und Aufnahmen bleiben erhalten.

Unter Linux installieren Sie stattdessen das neue Paket über das alte.

Hilfe > Neuigkeiten listet die Änderungen jeder Version auf, die neueste zuerst. Die Abschnittsüberschriften sind immer in Ihrer Sprache. Die Hinweise zu den drei neuesten Versionen erscheinen in Ihrer Sprache, sobald sie übersetzt sind, was kurz nach einer Veröffentlichung geschehen kann; bis dahin, und für ältere Versionen, sind sie auf Englisch.

## Fehlerbehebung {#troubleshooting}

- Hilfe > Protokollordner öffnen öffnet den Ordner mit den Protokolldateien des Programms, einschließlich des Protokolls der Zeitschriftenimporte und eines Protokolls pro Aufnahme.
- Hilfe > Protokoll und Debug-Informationen kopieren legt einen Bericht mit Programmversion, Ihrem System und frischen Protokollzeilen auf die Zwischenablage, bereit zum Einfügen in einen Fehlerbericht. Er enthält Ihre Stream-Adressen, in denen Ihre Anbieteranmeldung stecken kann; prüfen Sie ihn, bevor Sie ihn öffentlich teilen.

Häufige Probleme:

- Ein Sender spielt nicht: viele Anbieter erlauben nur einen Stream pro Konto zurzeit. Stoppen Sie andere Wiedergaben, Aufnahmen oder Downloads desselben Kontos und versuchen Sie es erneut.
- Ein Sender hat keine Zeitschrift: prüfen Sie, ob eine Ihrer EPG-Quellen ihn abdeckt, und importieren Sie die Zeitschrift erneut.
- Wiedergabe stockt: der integrierte Player stellt seinen Puffer selbst ein. Sie können internal_player_buffer_seconds und internal_player_max_buffer_seconds in der iptvclient.conf für einen geduldigeren Puffer erhöhen.
- Nachholen sagt, die Sendung sei nicht verfügbar: sie ist vermutlich älter als das Archiv Ihres Anbieters.

## Tastenkürzel {#keyboard-shortcuts}

Überall:

- F1: Hilfe zu dem, was Sie gerade benutzen.

Hauptfenster:

- Ctrl+M: Wiedergabelisten-Manager.
- Ctrl+E: EPG-Manager.
- Ctrl+I: EPG in Datenbank importieren.
- Ctrl+W: Jetzt im Programm.
- Ctrl+Shift+A: Kontoinformationen.
- Ctrl+D: den gewählten Sender zu den Favoriten hinzufügen bzw. entfernen.
- Entf: den gewählten Sender aus den Favoriten entfernen, in der Kategorie Favoriten.
- Ctrl+Shift+R: die Aufnahme des gewählten Senders starten oder stoppen.
- Ctrl+Shift+D: die Nachholen-Downloadfenster zeigen.
- Ctrl+Shift+J: den integrierten Player zeigen.
- Strg+0: Rückkehr zum vorherigen Kanal. Strg+H: Wählen Sie einen kürzlich angesehenen Kanal aus. Strg+G: Geben Sie eine Kanalnummer ein.
- Strg+Bild ab und Strg+Bild auf: nächster und vorheriger Sender in der Liste.
- Strg+Umschalt+I: Ansagen, was jetzt und als nächstes abgespielt wird, einschließlich Aufnahmestatus.
- Ctrl+Shift+P: den integrierten Player wiedergeben oder pausieren.
- Ctrl+Shift+S: den integrierten Player stoppen.
- Ctrl+Shift+C: übertragen oder verbinden.
- Ctrl+Pfeil auf und Ctrl+Pfeil ab: Lautstärke des integrierten Players.
- Enter: den gewählten Sender abspielen.
- Anwendungstaste oder Shift+F10: das Menü des Senders.
- Ctrl+Q: beenden.

Integrierter Player:

- Leertaste: die fokussierte Schaltfläche drücken, etwa Pause.
- Ctrl+P: wiedergeben oder pausieren.
- Ctrl+S: stoppen.
- Ctrl+R: aufnehmen.
- S: Durchlaufen Sie Untertitelspuren. I: Kündigen Sie an, was gerade gespielt wird. Umschalt+S: Untertitel vorlesen. C: aktuellen Untertitel vorlesen. Bild auf und Bild ab: frühere und spätere Untertitel.
- N und P: nächster und vorheriger Sender. Umschalt+I: Streaminformationen.
- Pfeil auf und ab: Lautstärke in 2%-Schritten; mit Ctrl 5%-Schritte.
- A: nächste Tonspur.
- D: Audioausgabegerät.
- Ctrl+C: übertragen.
- F11: Vollbild; Escape verlässt den Vollbildmodus.
- Ctrl+W: den Player ausblenden.
- Ctrl+Q: den Player schließen.

Quellenlisten im Wiedergabelisten-Manager und EPG-Manager:

- F2: umbenennen.
- Entf: löschen.
- Strg+E: bearbeiten.

## Hilfe holen {#support}

Fragen, Fehlerberichte und Release-Neuigkeiten:

- Die SerrebiProjects-Telegrammgruppe: https://t.me/SerrebiProjects
- Fehlerberichte und Vorschläge auf GitHub: https://github.com/serrebidev/Accessible-IPTV-Client/issues

Hilfe > Über… zeigt die laufende Version und verlinkt beides. Bei einem Problem liefert Hilfe > Protokoll und Debug-Informationen kopieren die nötigen Einzelheiten. Hilfe > Problem auf GitHub melden fragt nach Titel und Beschreibung und öffnet dann die GitHub-Seite für ein neues Issue mit beidem und Ihrer Version; melden Sie sich an und drücken Sie „Create“.

Kann der Browser den Bericht nicht öffnen, wählen Sie „Erneut versuchen“ oder kopieren Sie Titel und Beschreibung mit „Bericht kopieren“.

## Persönliche Werkzeuge {#personal-tools}

Wählen Sie in einer benannten Favoritenliste einen fehlenden Kanal und „Fehlenden Kanal neu zuordnen“. Suchen Sie den Ersatzkanal und bestätigen Sie die Auswahl. Der Listenplatz bleibt erhalten.

Lassen Sie die Anwendung für geplante Aufnahmen, Erinnerungen und Suchmeldungen geöffnet. Erinnerungen und Suchmeldungen wecken keinen schlafenden Computer. Geplante Aufnahmen können unter Windows einen Weckzeitgeber anfordern, wenn die unter Geplante Aufnahmen beschriebene Option aktiviert ist.

- Aufnahmen > Aufnahme nach Uhrzeit planen funktioniert ohne Programmführer. Geben Sie Ortszeiten als JJJJ-MM-TT HH:MM ein; bei der Zeitumstellung müssen Sie mehrdeutige Zeiten auswählen. Über Zeiten bearbeiten ändern Sie geplante Aufnahmen oder das Ende laufender Aufnahmen. Verbindungskonflikte benötigen Bestätigung gemäß dem Abschnitt Geplante Aufnahmen; maximal sieben Tage Dauer.
- Bei Abrufvideos springen Ctrl+Left/Right 10 Sekunden und Ctrl+Shift+Left/Right 60 Sekunden. Ctrl+T öffnet den Zeitsprung, T liest vergangene, gesamte und verbleibende Zeit vor. Die Tasten sind konfigurierbar. Der Stream muss Zeitsprünge und eine bekannte Dauer unterstützen; Live-Wiedergabe bleibt unverändert.
- Ansicht > Favoritenlisten verwaltet bis zu 50 benannte Listen mit je 2000 Sendern neben den bisherigen Favoriten. Wählen Sie vor dem Öffnen den hinzuzufügenden Sender. Nach oben/unten oder Ctrl+Up/Down ändert die Reihenfolge. Fehlende Sender bleiben erhalten, sind aber erst nach ihrer Rückkehr abspielbar.
- Ansicht > Gespeicherte Programmsuchen speichert bis zu 30 Titel- oder Beschreibungssuchen für alle Sender, den gewählten Sender oder eine Momentaufnahme einer Favoritenliste. Nach Guide-Importen und alle 15 Minuten werden die nächsten 14 Tage durchsucht. Pro Suche erscheinen höchstens 500 Treffer; schränken Sie längere Listen ein. Ansageeinstellungen steuern neue Treffer. Ergebnisse können Erinnerungen oder Aufnahmen anlegen.
- Der verschlüsselte Einstellungsexport enthält auch Aufnahmepläne, Erinnerungen und Suchverlauf, jedoch keine Mediendateien. Der Import zeigt Ersetzungszahlen und schließt die App; öffnen Sie sie erneut. Beenden Sie zuvor Aufnahmen und Downloads. Vergangene oder zuvor laufende Aufnahmen starten nicht neu. Ältere Sicherungen ersetzen nur Einstellungen und behalten lokale Pläne und Erinnerungen. Vor dem Import wird eine überprüfte verschlüsselte Wiederherstellungskopie Ihrer aktuellen Einstellungen unter ihrem eigenen neuen Passwort gespeichert; erst dann wählen Sie die Sicherung und geben deren vorhandenes Passwort ein. Leere oder nicht übereinstimmende Passwörter können korrigiert und erneut versucht oder abgebrochen werden, ohne Ihre Einstellungen zu ändern.

Ansicht > Benachrichtigungsverlauf hält die letzten 200 eingereihten Benachrichtigungen der aktuellen Sitzung bereit. Wählen Sie einen Eintrag für Details; Aktualisieren erneuert die Liste, Details kopieren kopiert den Text. Erkennbare Zugangsdaten in URLs und entsprechenden Textzeilen werden im Verlauf und beim Kopieren verdeckt. Beliebige Nachrichten können trotzdem private Angaben enthalten. Verlauf löschen verlangt Bestätigung. Beim Beenden geht der Verlauf verloren; vorhandene Protokolldateien bleiben unverändert.

Das Speichern von Erinnerungen und Suchverläufen sowie Verschlüsselung und Dateizugriffe bei Sicherungen laufen im Hintergrund. Fehlgeschlagene Schreibvorgänge erhalten die alten Daten. Ungültige Erinnerungs- oder Aufnahmestatus-Einträge werden erst nach Sicherung der Originaldatei übersprungen; schlägt die Sicherung fehl, werden Änderungen gesperrt. Aufnahmeindizes haben eine gemeinsame Lese-/Schreibgrößenbegrenzung; übergroße Ersatzdateien überschreiben den bisherigen Index nicht.
