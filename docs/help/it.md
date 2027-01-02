<!--
Guida utente di Accessible IPTV Client, in italiano. Il riferimento inglese è
docs/help/en.md. Nota per i traduttori: mantenere gli identificativi
{#topic ID} invariati; tradurre solo il testo dell'intestazione. Una sezione
non ancora tradotta può semplicemente essere omessa; F1 aprirà allora la
sezione in inglese.
-->

# Guida utente di Accessible IPTV Client {#user-guide}

Accessible IPTV Client riproduce televisione in diretta, radio e video on demand da provider IPTV. È costruito per la tastiera e per i lettori di schermo come NVDA, JAWS, Narrator e Orca, e regge playlist e guide ai programmi molto grandi.

Questa guida spiega ogni parte del programma. Premere F1 in un punto qualsiasi del programma per aprirla alla sezione su ciò che si sta usando in quel momento.

## Usare questa guida {#using-help}

La finestra della guida ha quattro parti, in ordine di tabulazione:

- Argomenti: l'elenco delle sezioni. Muoversi con le frecce sposta il testo della guida a quella sezione. Premere Invio per entrare direttamente nel testo.
- Testo della guida: tutta la guida come un unico documento di sola lettura. Leggerlo con le frecce o con il comando di lettura continua del proprio lettore di schermo; selezionare e copiare il testo funziona come in qualsiasi documento.
- Trova: digitare una parola e premere Invio per saltare al punto successivo in cui compare.
- Chiudi.

Tasti nella finestra della guida:

- Ctrl+F: andare al campo Trova.
- F3: trovare la corrispondenza successiva. Shift+F3: trovare la precedente.
- F1: tornare a questa sezione.
- Escape: chiudere la guida e tornare a dove si era.

F1 è sensibile al contesto. Premuto su una voce di menu, in una finestra di dialogo, nel lettore integrato o su un controllo della finestra principale, apre la guida alla sezione su quell'elemento. Dove non è ancora stata scritta una sezione, la guida si apre all'inizio. Aiuto > Guida utente la apre sempre all'inizio.

La guida fa parte del programma, quindi funziona senza connessione a Internet. Viene mostrata nella lingua dell'interfaccia del programma quando esiste una traduzione, altrimenti in inglese.

## Primi passi {#getting-started}

1. Aprire File > Gestione playlist (Ctrl+M) e aggiungere il proprio provider: un file o un indirizzo di playlist M3U, un account Xtream Codes, o un account Stalker Portal. Scegliere OK. I canali si caricano in background.
2. Se il provider fornisce un indirizzo della guida ai programmi (EPG), aggiungerlo in File > Gestione EPG (Ctrl+E). Gli account Xtream Codes possono aggiungerlo per voi.
3. Importare la guida con File > Importa EPG nel database (Ctrl+I). Viene eseguita in background e avvisa quando ha finito.
4. Scegliere una categoria, scegliere un canale e premere Invio per riprodurlo.

Playlist, sorgenti della guida e impostazioni restano tra le sessioni: va fatto solo una volta.

## La finestra principale {#main-window}

La finestra principale è dove si sfogliano e si riproducono i canali. Tab passa tra i controlli in quest'ordine, e Shift+Tab torna indietro:

1. Vista playlist: quale playlist sfogliare.
2. Categorie: i gruppi di canali.
3. Cerca: filtra l'elenco dei canali.
4. Canali: i canali della categoria scelta, o i risultati della ricerca.
5. Descrizione dell'episodio: cosa va in onda ora sul canale evidenziato.
6. URL del flusso: l'indirizzo del canale evidenziato, visibile solo quando Opzioni > Mostra l'URL del flusso è attiva.

Dopo l'ultimo controllo, Tab torna al primo.

Su Linux, i menu descritti da questa guida si trovano sotto il pulsante Menu in alto alla finestra.

### Vista playlist {#playlist-view}

Quando si ha più di una playlist, l'elenco Vista playlist sceglie cosa mostrano categorie e canali: tutte le playlist, o una sola. La scelta viene ricordata.

### Categorie {#categories}

L'elenco delle categorie contiene i gruppi di canali delle playlist. Le sue prime righe sono Tutti i canali e, una volta aggiunti, Preferiti. Ogni riga dice quanti canali contiene.

- Le frecce su e giù scorrono le categorie senza cambiare l'elenco dei canali, così si possono prima ascoltare.
- Invio apre la categoria evidenziata e passa all'elenco dei canali.
- Tab apre la categoria evidenziata e passa al campo Cerca.
- Le frecce sinistra e destra comprono ed espandono una categoria con sottogruppi.

Su una categoria, il tasto applicazioni o Shift+F10 offre Nascondi e Scegli categorie. Una categoria nascosta non compare nell'elenco delle categorie, in Tutti i canali né nelle ricerche; i suoi canali preferiti restano in Preferiti. Visualizza > Scegli categorie elenca ogni categoria con una casella di controllo, per nasconderne o mostrarne molte insieme. I canali in diretta e i video on demand hanno ciascuno il proprio elenco.

### Ricerca {#search}

Digitare il nome del canale, anche parziale, e premere Invio o Tab. Svuotare il campo e premere Invio per visualizzare nuovamente l’intera categoria. Per cercare per titolo un programma in onda, premere Ctrl+W e usare il filtro.

### L'elenco dei canali {#channel-list}

L'elenco dei canali mostra i canali della categoria o ricerca scelta.

- Invio riproduce il canale evidenziato.
- Il tasto applicazioni, Shift+F10 o un clic destro apre il menu del canale: Riproduci, Aggiungi ai preferiti o Rimuovi dai preferiti, Registra o Ferma la registrazione, Programma registrazione, Visualizza EPG…, e Replay per i canali che hanno un archivio.
- Ctrl+D aggiunge il canale ai preferiti o lo rimuove. Nella categoria Preferiti, Canc lo rimuove.
- Ctrl+Shift+R avvia la registrazione del canale; premuto di nuovo, la ferma.
- Ctrl+G richiede un numero di canale e riproduce il canale corrispondente. Ctrl+0 ritorna al canale precedente e Ctrl+H apre Guardati di recente.
- Ctrl+Shift+I annuncia il canale corrente, gli orari dei programmi, il programma successivo e lo stato della registrazione senza spostare il focus.

I canali preferiti sono marcati "(Preferito)", e ogni riga nomina anche la trasmissione in onda quando la guida la conosce. Quando una ricerca ha trovato anche trasmissioni, le sue righe nominano la trasmissione e il canale su cui va.

Ctrl+Pag giù e Ctrl+Pag su riproducono il canale successivo e quello precedente dell'elenco sullo schermo. Visualizza > Ordina canali ordina l'elenco secondo la playlist, il nome o il numero del canale, oppure mette per primi i film e le serie più recenti.

### Descrizione dell'episodio e URL del flusso {#episode-description}

Tab dall'elenco dei canali raggiunge la Descrizione dell'episodio: la trasmissione in onda sul canale evidenziato, con orari e descrizione, e cosa viene dopo. Shift+Tab torna subito all'elenco dei canali. Il testo segue il canale evidenziato.

Quando Opzioni > Mostra l'URL del flusso è attiva, il campo URL del flusso arriva un Tab dopo. Mostra l'indirizzo del canale, utile quando si segnala un problema. La maggior parte lo lascia spento.

## Preferiti {#favorites}

I preferiti tengono in un posto solo i canali che si guardano di più. Premere Ctrl+D su un canale, usare il suo menu, o Visualizza > Aggiungi ai preferiti. I preferiti compaiono nella categoria Preferiti vicina all'inizio dell'elenco delle categorie, e Visualizza > Vai ai preferiti porta lì.

Per togliere un preferito, premere di nuovo Ctrl+D su di esso, o Canc nella categoria Preferiti.

I preferiti sono salvati per provider e canale, non per indirizzo di flusso: sopravvivono quindi a un aggiornamento della playlist. Nulla del proprio account è salvato con loro.

Visualizza > Guardati di recente elenca i canali riprodotti. Visualizza > Canale precedente (Ctrl+0) torna al canale guardato prima di questo.

Negli elenchi dei preferiti puoi esportare un solo elenco mantenendo l’ordine dei canali, senza indirizzi dei flussi né credenziali. Importalo sull’altro computer con un nuovo nome. Verifica gli abbinamenti e scegli il canale locale in caso di ambiguità. Le voci da associare mantengono la posizione e possono essere completate in seguito.

## Video on demand {#video-on-demand}

Visualizza > Video on demand (film && serie) cambia l'elenco delle categorie dai canali in diretta ai film e alle serie del provider. Le categorie si chiamano Movies o Series seguiti dalla categoria del provider. Scegliere una serie elenca i suoi episodi in ordine di stagione ed episodio. Premere Invio per riprodurre un film o un episodio.

Visualizza > TV in diretta && Replay torna ai canali in diretta. Il campo di ricerca si svuota al cambio.

Il video on demand funziona meglio con gli account Xtream Codes, che descrivono bene il loro catalogo. Per le semplici playlist M3U il programma riconosce film e serie dai nomi dei gruppi e dalla numerazione degli episodi.

Lettore > Riproduci automaticamente l’episodio successivo è disattivato per impostazione predefinita. Se attivato, un episodio terminato normalmente avvia un conto alla rovescia di dieci secondi per quello successivo identificato. Riproduci ora parte subito; Annulla o Escape interrompe la continuazione. Un arresto manuale o un errore anticipato non la avvia. Cambiare riproduzione o elenco annulla una continuazione non più valida; senza un episodio successivo inequivocabile, la riproduzione termina.

Riproduzione > Episodio precedente (Ctrl+PagSu) ed Episodio successivo (Ctrl+PagGiù) cambiano episodio nella serie attuale. Le scorciatoie sono configurabili. La riproduzione continua durante la ricerca. Un episodio assente o ambiguo non provoca cambiamenti. Una nuova riproduzione o una modifica della playlist invalida la ricerca precedente.

Continua a guardare permette di scegliere il tipo: video su richiesta o registrazioni. Le posizioni locali sono salvate separatamente. Il controllo cerca in background solo nelle cartelle configurate e richiede percorso e caratteristiche del file corrispondenti. I file mancanti o sostituiti non vengono riprodotti. Rimozione e cancellazione delle posizioni interessano solo il tipo selezionato.

Tutti i film e le serie, in cima all'elenco delle categorie, contiene l'intero catalogo, quindi una ricerca lì copre ogni categoria. Ctrl+D aggiunge un film o una serie ai Preferiti, che allora compaiono come categoria. Il tasto applicazioni su un titolo offre anche Scarica, che salva il film o l'episodio con le registrazioni, e Dettagli, che legge trama, interpreti, genere e valutazione quando il fornitore li ha.

## Gestione playlist {#playlist-manager}

File > Gestione playlist (Ctrl+M) elenca le sorgenti delle playlist. Si apre con il focus sull'elenco.

- Aggiungi file: una playlist M3U o M3U8 sul computer.
- Aggiungi URL: l'indirizzo Internet di una playlist M3U.
- Aggiungi Xtream Codes: un account Xtream Codes.
- Aggiungi Stalker Portal: un account portale Stalker (MAG).

Su una sorgente dell'elenco, il tasto applicazioni o Shift+F10 apre il suo menu: Copia URL, Rinomina (F2) e Elimina (Canc). Un nome dato a una sorgente è solo un'etichetta; non cambia la sorgente.

Aggiorna (F5) nello stesso menu scarica di nuovo quella playlist, ricarica i canali e avvisa quando ha finito. Una nuova playlist va prima salvata con OK. Le playlist vengono aggiornate anche a ogni avvio del programma e ogni tre ore. Viene aggiornata solo la playlist evidenziata; le altre mantengono i loro canali. Per aggiornare tutte le playlist, premi prima Ctrl+A nell'elenco.

Scegliere OK per mantenere le modifiche, o Annulla per scartarle. I canali si ricaricano dopo OK.

Modifica (Ctrl+E) nello stesso menu cambia l'indirizzo di una sorgente o i dati di un account. Un account modificato mantiene i preferiti e le categorie nascoste.

### Account Xtream Codes {#xtream-codes}

Un account Xtream Codes richiede l'indirizzo del server, il nome utente e la password, che dà il provider. Il nome è la propria etichetta per l'account. Lasciare spuntata "Aggiungi automaticamente l'URL XMLTV" per aggiungere la guida del provider alla Gestione EPG allo stesso tempo.

Gli account Xtream Codes danno anche video on demand, replay dove il provider lo offre, e lo stato dell'account in File > Informazioni account.

### Account Stalker Portal {#stalker-portal}

Un account Stalker Portal richiede l'indirizzo del portale e l'indirizzo MAC registrato dal provider. Alcuni portali vogliono anche utente e password. "MAC casuale" inventa un nuovo indirizzo MAC, utile solo quando il provider chiede di sceglierne uno. "Prova ad aggiungere l'XMLTV del provider" aggiunge la guida del portale quando ce l'ha.

## Guida ai programmi (EPG) {#epg}

La guida ai programmi, o EPG, dice cosa va in onda su ciascun canale ora e dopo. Proviene da file XMLTV pubblicati dal provider o da un'altra fonte. Il programma li importa in un database locale, e lo usa per la descrizione dell'episodio, In onda ora, Visualizza EPG…, gli elenchi di replay e le ricerche.

Visualizza > Assegna guida programmi consente di scegliere il canale della guida associato al canale in diretta selezionato. Cercare per nome o identificativo, selezionare una voce e premere OK. Usa associazione automatica rimuove la scelta manuale. La scelta viene salvata separatamente per ogni playlist o fornitore e si applica ai titoli dei programmi, alla guida, alle ricerche e alle registrazioni programmate. Se l’identificativo scompare dopo un’importazione, i dati restano indisponibili finché non si corregge la scelta o si ripristina l’associazione automatica.

### Gestione EPG {#epg-manager}

File > Gestione EPG (Ctrl+E) elenca le sorgenti della guida.

- Aggiungi file: un file XMLTV sul computer (.xml o .xml.gz).
- Aggiungi URL: l'indirizzo Internet di una guida XMLTV.

Usa anche l'EPG indicato da ogni playlist: molte playlist indicano il proprio EPG nella prima riga. Finché questa casella è selezionata (lo è per impostazione predefinita), questi EPG vengono importati insieme alle sorgenti qui sopra, e un EPG che hai già aggiunto non viene importato due volte.

Il tasto applicazioni o Shift+F10 su una sorgente apre il suo menu: Copia URL, Rinomina (F2) e Elimina (Canc). Scegliere OK per mantenere le modifiche.

Modifica (Ctrl+E) cambia l'indirizzo di una guida. Se gli orari di una guida sono sbagliati di una quantità fissa, Opzioni > Spostamento orario della guida li anticipa o li posticipa dei minuti indicati, poi importa di nuovo le guide.

### Importare la guida {#import-epg}

File > Importa EPG nel database (Ctrl+I) scarica ogni sorgente della guida e la carica nel database della guida. Va in background, così si può continuare a guardare e sfogliare, e un messaggio avvisa quando ha finito. Le guide grandi possono impiegare diversi minuti.

La guida viene anche rinfrescata automaticamente di tanto in tanto, in silenzio. I canali sono abbinati alla guida dal loro identificativo e dai nomi, incluse le usuali varianti di paese e qualità nei nomi dei canali.

Se una guida importata non compare per un canale, controllare che una delle sorgenti lo copra, poi importare di nuovo. L'importazione scrive un registro dettagliato; vedere Risoluzione dei problemi.

### In onda ora {#whats-on-now}

Nella guida ai programmi per orario, inserire la data e l’ora locali. Scegliere tutti i canali, i preferiti o un elenco con nome, quindi Mostra programmi. Ogni riga indica canale, titolo, inizio e fine. Per il programma selezionato è possibile pianificare una registrazione o un promemoria.

File > In onda ora (Ctrl+W) elenca ogni trasmissione in onda adesso su tutti i canali, come "trasmissione - canale".

- Digitare lettere salta alla prima trasmissione che inizia con esse.
- Tab passa al campo Filtro; digitare lì restringe l'elenco alle trasmissioni o canali corrispondenti.
- Invio o il pulsante Riproduci riproduce il canale.
- Programma registrazione, o il menu della trasmissione, ne programma la registrazione.
- Escape chiude la finestra.

Nella guida per orario, seleziona una trasmissione e apri Dettagli del programma per leggere la descrizione, il titolo e il numero dell’episodio, se disponibili. Esc riporta alla riga selezionata.

### Guida del canale (Visualizza EPG) {#channel-epg}

Visualizza EPG…, nel menu di un canale, elenca le trasmissioni di quel canale da quella in onda fino a dove arriva la guida. La trasmissione in onda viene prima.

- Tab alterna tra l'elenco e la descrizione della trasmissione evidenziata.
- Il tasto applicazioni o Shift+F10 su una trasmissione offre Programma registrazione.
- Escape chiude la finestra.

Il promemoria offre Ricorda di nuovo tra 5 minuti e, prima dell’inizio, Ricorda all’inizio del programma. Il rinvio viene salvato e mantenuto dopo il riavvio; deve precedere la fine del programma. Chiudi conferma l’avviso. L’applicazione deve rimanere aperta; questi promemoria non riattivano il computer.

Esporta nel calendario, nel menu contestuale di un programma o per un promemoria selezionato, salva un file .ics. Include titolo, canale e orari di inizio e fine in UTC, visualizzabili nel fuso del calendario. Non pianifica registrazioni o riattivazioni del computer e non avvia la riproduzione.

Nei promemoria dei programmi, consultare le modifiche alla guida per confrontare l’orario precedente con quello nuovo e confermare il cambiamento. Per un avviso rinviato è possibile mantenere il rinvio rispetto al nuovo inizio o ripristinare il consueto anticipo. Selezionare la casella di notifica per ricevere avvisi dopo gli aggiornamenti della guida.

## Replay {#catch-up}

I canali che tengono un archivio permettono di guardare trasmissioni già andate in onda. Questi canali hanno Replay nel loro menu nell'elenco dei canali. Apre la finestra di replay del canale, che elenca le trasmissioni passate con data e ora.

- Le frecce su e giù scorrono le trasmissioni.
- Invio riproduce la trasmissione evidenziata.
- Il tasto applicazioni o Shift+F10 apre il suo menu: Apri, per riprodurla, e Scarica, per salvarla in un file.
- Tab passa alla descrizione della trasmissione e torna.
- Escape chiude la finestra.

Chiudendo il lettore integrato dopo aver guardato una trasmissione in replay, si torna all'elenco dei replay alla stessa trasmissione.

Quanto indietro si possa andare dipende dal provider, di solito pochi giorni.

### Download dei replay {#catch-up-downloads}

Scarica salva una trasmissione in replay nella cartella dei download (vedi Registrazioni), nominata per canale e mandata in onda della trasmissione. Ogni download ha la sua finestra con avanzamento, tempo trascorso, tempo rimanente e dimensione finora, tutto in un campo di sola lettura.

- Escape, o chiudere la finestra, la nasconde; il download continua.
- Visualizza > Mostra download (Ctrl+Shift+D) riporta le finestre di download.
- Annulla ferma il download dopo aver chiesto conferma. Un download annullato non può essere ripreso.

Se un download fallisce, la finestra dice perché e riprova da sola qualche volta quando il problema può essere temporaneo. Molti provider permettono un solo flusso alla volta; fermare altra riproduzione dello stesso account se un download è rifiutato.

## Lettore integrato {#built-in-player}

Il lettore integrato riproduce i canali dentro il programma. Si apre quando si riproduce un canale, salvo che Opzioni > Mostra il lettore con Invio sia spenta; allora la riproduzione parte senza mostrare la finestra.

Il lettore integrato riproduce tramite VLC, quindi VLC deve essere installato sul computer; il programma non include VLC. Se VLC manca, la riproduzione di un canale te lo segnala invece di fallire in silenzio: installa VLC 3.0 o versioni successive e riprova.

I suoi controlli, in ordine di tabulazione: Riproduci/Pausa, Ferma, Registra, Trasmetti, Schermo intero, il cursore del Volume e Scegli traccia audio.

Tasti nel lettore:

- Spazio: preme il pulsante con il focus, così su Riproduci/Pausa mette in pausa e riprende.
- Ctrl+P: riprodurre o mettere in pausa.
- Ctrl+S: fermare.
- Ctrl+R: registrare ciò che si guarda, e fermare quella registrazione.
- Frecce su e giù: volume a passi del 2%. Ctrl+Su e Ctrl+Giù: passi del 5%.
- A: traccia audio successiva.
- S: traccia dei sottotitoli successiva, incluso Off. Riproduzione > Sottotitoli ti consente di scegliere una traccia o caricare un file di sottotitoli esterno.
- Maiusc+S: attiva o disattiva la lettura dei sottotitoli.
- C: leggere il sottotitolo attuale, o l'ultimo mostrato.
- Pag su e Pag giù: tornare indietro tra i sottotitoli già mostrati e di nuovo avanti fino al più recente.
- I: annuncia il canale corrente, gli orari dei programmi, il programma successivo e lo stato della registrazione.
- D: scegliere il dispositivo di uscita audio.
- Ctrl+C: trasmettere a un dispositivo.
- F11: schermo intero acceso o spento. Escape lo lascia.
- Ctrl+W: nascondere la finestra del lettore; la riproduzione continua.
- Ctrl+Q: chiudere il lettore e fermare la riproduzione.

Gli stessi comandi sono nel menu Riproduzione del lettore. Il lettore si riconnette da solo quando un flusso in diretta si interrompe, e mantiene la traccia audio scelta.

Disattiva / Riattiva audio silenzia il lettore integrato senza sospendere riproduzione o registrazione. I tasti predefiniti sono Ctrl+Maiusc+M nella finestra principale e M nel lettore; entrambi si possono modificare nelle impostazioni delle scorciatoie. L’audio rimane disattivato dopo cambi di canale e riconnessioni. Lettore > Memorizza il volume di ogni canale è inizialmente disabilitato e, quando attivo, ricorda il volume scelto separatamente per playlist o fornitore. I canali privi di un valore salvato usano il volume generale del lettore. Queste funzioni non modificano il volume dello screen reader.

Nel menu Riproduzione del lettore integrato, Aggiungi segnalibro con nome salva la posizione corrente di contenuti su richiesta o registrazioni locali. Sono necessari lo spostamento nella riproduzione e una durata nota. Segnalibri con nome mostra quelli del contenuto attuale: Invio o Vai al segnalibro raggiunge la posizione; Rinomina ed Elimina gestiscono la voce selezionata. I nomi devono essere unici all’interno del contenuto. Sono disponibili fino a 1000 segnalibri complessivi, separati dalla posizione di ripresa automatica.

Con il buffer locale attivo, Riproduzione > Salva gli ultimi minuti crea un nuovo file MPEG-TS. Indica la durata in secondi e scegli un nome per il file. Vengono salvati segmenti interi, quindi l’estratto può iniziare un po’ prima. Puoi annullare l’esportazione.

N e P riproducono il canale successivo e quello precedente dell'elenco della finestra principale. Maiusc+I apre Informazioni sul flusso, con la dimensione dell'immagine, i formati video e audio e il buffer. Nel menu Riproduzione, Ritardo audio corregge un suono in anticipo o in ritardo sull'immagine nel flusso attuale, e Formato dell'immagine cambia un'immagine allungata o schiacciata finché non si chiude il lettore.

### Tracce audio {#audio-tracks}

I canali possono portare più tracce audio, come altre lingue o audiodescrizione. Premere A per passare alla traccia successiva, usare Riproduzione > Traccia audio, o Tab fino a Scegli traccia audio, che nomina sempre la traccia in riproduzione.

Una traccia scelta è ricordata per quel canale e torna la volta successiva. Per sceglierle in automatico vedere Traccia audio preferita.

### Lettura dei sottotitoli {#subtitle-speech}

Durante la riproduzione di una registrazione MKV locale, nel menu di riproduzione scegli **Leggi ad alta voce una traccia di sottotitoli incorporata**, poi seleziona la lingua e la traccia. Se la lettura dei sottotitoli è attiva, il testo viene letto in sincronia con la registrazione. Puoi riascoltare il sottotitolo attuale o il precedente. Le tracce basate su immagini sono segnalate. La lettura termina quando cambi sorgente dei sottotitoli o interrompi la riproduzione.

Il testo dei sottotitoli appare nel video quando lo stream lo fornisce. Riproduzione > Carica file sottotitoli accetta un file di sottotitoli esterno. Attiva Riproduzione > Leggi i sottotitoli ad alta voce (Maiusc+S) e la voce selezionata leggerà ogni sottotitolo di un file SRT, ASS, SSA o WebVTT caricato non appena compare, anche con la finestra del lettore nascosta. Il sottotitolo corrente è mostrato anche come testo alla fine dei controlli del lettore. Il lettore integrato non può ancora leggere ad alta voce i sottotitoli inclusi nello stream.

Riproduzione > Leggi il sottotitolo attuale (C) legge il sottotitolo sullo schermo, o l'ultimo mostrato se sullo schermo non ce n'è nessuno. Riproduzione > Sottotitolo precedente (Pag su) e Sottotitolo successivo (Pag giù) scorrono i sottotitoli già mostrati, così puoi riascoltare una riga che ti è sfuggita. Non leggono mai oltre la riproduzione e funzionano sia con Leggi i sottotitoli ad alta voce attivo sia disattivato. In Windows, Opzioni > Lettura dei sottotitoli > Velocità della voce dell’applicazione… consente di scegliere un valore da -10 a 10; 0 è normale. Non modifica la velocità del contenuto né le impostazioni dello screen reader.

Riproduzione > Sincronizzazione sottotitoli (Ctrl+Maiusc+T) regola fino a dieci minuti in entrambe le direzioni, in millisecondi con incrementi di 500 ms. I valori positivi ritardano visualizzazione e lettura dei file di sottotitoli. Ripristina imposta zero; Annulla conserva il valore precedente. Un nuovo contenuto ripristina il valore iniziale. La velocità del contenuto e del lettore di schermo resta invariata.

Durante la riproduzione di una registrazione locale, il menu di riproduzione permette di cercare parole nel file di sottotitoli caricato o nella traccia di testo incorporata. Selezionare un risultato e premere Invio per raggiungerlo. La velocità può variare da 0,75× a 2×. Selezionare la velocità normale per tornare a 1×.

In Riproduzione, **Salva trascrizione dei sottotitoli** esporta la traccia di testo con gli orari. Nei risultati di ricerca, selezionare le righe e scegliere **Salva sottotitoli selezionati**. Selezionare una sola riga e premere Invio per raggiungere quella posizione.

### Dispositivo di uscita audio {#audio-output-device}

Riproduzione > Dispositivo di uscita audio… (D) sceglie gli altoparlanti o le cuffie che il lettore usa, per esempio per tenere lontano il suono della TV dal proprio lettore di schermo. Predefinito di sistema segue il dispositivo predefinito di Windows. La scelta è ricordata.


### Equalizzatore {#equalizer}

Nella finestra del lettore, aprire Riproduzione > Equalizzatore per modellare il suono del lettore integrato. Percorrere i controlli con Tab: un interruttore Attiva equalizzatore, una scelta di Preimpostazione (Piatto, Rinforzo dei bassi, Rinforzo degli acuti, Chiarezza vocale, Classica, Rock, Pop, Dance, Morbido e Cuffie), un cursore Preamplificatore e dieci cursori di banda da 60 Hz a 16 kHz. I tasti freccia regolano il cursore attivo di un decibel, da -20 a +20, e ogni cursore annuncia la sua banda e il suo valore. Le modifiche si sentono subito; scegliere una preimpostazione attiva l'equalizzatore, e spostare un cursore trasforma la preimpostazione in Personalizzato. Reimposta riporta ogni cursore a zero. OK salva le impostazioni; Annulla, o Esc, ripristina le impostazioni con cui la finestra si è aperta. Le impostazioni sono ricordate tra le sessioni e valgono per ogni canale che il lettore integrato riproduce. I lettori esterni mantengono le proprie impostazioni del suono, quindi l'equalizzatore non cambia ciò che riproducono.

### Pilotare il lettore dalla finestra principale {#player-from-main-window}

Il menu Lettore della finestra principale agisce sul lettore integrato senza passarci:

- Mostra lettore integrato: Ctrl+Shift+J.
- Riproduci/Pausa: Ctrl+Shift+P.
- Ferma: Ctrl+Shift+S.
- Trasmetti / Connetti…: Ctrl+Shift+C.
- Ctrl+Su e Ctrl+Giù cambiano il volume.

## Lettore multimediale {#media-player}

Opzioni > Lettore multimediale da usare sceglie cosa riproduce i canali: il Lettore integrato, o un lettore esterno come VLC, MPC, MPC-BE, MPV, PotPlayer, Kodi o SMPlayer. Lettore personalizzato… permette di scegliere qualsiasi altro programma dal suo file.

Registrazione, download di replay e trasmissione funzionano uguale con qualsiasi lettore scelto. Le funzioni della traccia audio e i tasti del lettore descritti in questa guida appartengono al lettore integrato.

## Traccia audio preferita {#preferred-audio-track}

Opzioni > Traccia audio preferita fa scegliere da solo una traccia audio al lettore integrato.

- "Preferisci una traccia di audiodescrizione quando il canale ne ha una" sceglie l'audiodescrizione ovunque sia offerta. Riconosce i nomi che i provider usano davvero in più lingue, come audio description, AD, Audiodeskription e Hörfilm, e la marcatura che i broadcaster mettono su tali tracce.
- Il campo di testo accetta nomi di tracce o lingue, le più volute per prime, separate da virgole, per esempio: audio description, Italian. Lasciato vuoto, resta la traccia con cui un canale parte.

Una traccia scelta a mano nel lettore è ricordata per quel canale e ha la precedenza su queste regole la prossima volta che lo si guarda. L'ultima traccia scelta in qualsiasi posto è usata per i canali dove non ne è mai stata scelta una.

Le registrazioni seguono la stessa scelta. Una registrazione di solo audio tiene l'unica traccia che si sarebbe sentita, e una video tiene tutte le tracce marcando quella come predefinita.

## Registrazioni {#recordings}

Seleziona una o più registrazioni nella raccolta e aggiungile alla coda di riproduzione. Apri la coda per verificarne l’ordine. Usa Ctrl+Freccia su o giù per spostare una voce e Canc per rimuoverla. Ogni registrazione parte dall’inizio. Arrestando il lettore si interrompe la sequenza. Puoi anche fermarla al termine della registrazione corrente. La coda si arresta se un file manca, è cambiato o è ancora in fase di registrazione. In **Capitoli della registrazione** puoi scegliere un capitolo per titolo e orario di inizio e raggiungerlo con Invio.

Nella raccolta delle registrazioni, selezionare un file e aprire l’elenco degli orari dei problemi. Premere Invio su una voce per avviare il lettore integrato da quel punto. Le posizioni stimate sono segnalate. È necessario il registro corrispondente al file.

Il programma può registrare qualsiasi canale in un file mentre si guarda altro, o senza nulla in riproduzione.

- Registrazioni > Avvia registrazione (Ctrl+Shift+R) registra il canale evidenziato. Premuto di nuovo, si ferma.
- Registra nel menu di un canale fa lo stesso, e Registra nel lettore integrato (Ctrl+R) registra ciò che si sta guardando.
- Registrazioni > Ferma la registrazione ferma la registrazione del canale evidenziato, e Ferma tutte le registrazioni le ferma tutte.
- Registrazioni > Apri cartella delle registrazioni apre la cartella dove i file sono salvati.
- Registrazioni > Imposta cartella download… sceglie quella cartella. I download dei replay vanno lì anch'essi.
- Ogni registrazione scrive un file di registro nella cartella logs dentro la cartella delle registrazioni. Se una registrazione termina con un avviso o un errore, il suo messaggio include un riepilogo delle righe di avviso, errore ed errore fatale trovate nel registro. Apri il registro per i dettagli. Il registro termina con un riepilogo: quanto doveva durare la registrazione, quanto è durata davvero e tutti gli avvisi e gli errori raggruppati per tipo, con i momenti in cui si sono verificati.

Registrare ciò che si guarda nel lettore integrato usa la stessa connessione al provider, quindi funziona anche con account che permettono un solo flusso alla volta.

Quando si arresta una registrazione o si chiude il programma, l’app attende che il file venga finalizzato. Il tempo concesso dipende dal file e dal formato.

Registrazioni > Controllo spazio per le registrazioni verifica lo spazio libero ogni cinque secondi durante la registrazione. L’avviso è attivo per impostazione predefinita sotto 1024 MiB. L’arresto automatico è inizialmente disabilitato: abilitarlo e scegliere una soglia, inizialmente di 256 MiB, per richiedere la corretta chiusura dei file prima che l’unità si riempia. La soglia di avviso non può essere inferiore a quella di arresto. Le registrazioni sulla stessa unità condividono un avviso; se l’arresto è attivo, vengono fermate tutte quelle interessate. Il controllo non riserva spazio né garantisce la chiusura dei file su un’unità piena o scollegata.

Registrazioni > Raccolta registrazioni elenca i file completati in un massimo di 20 cartelle, compresa quella di registrazione attuale. Aggiungi cartella include una cartella esistente senza cambiare la destinazione delle nuove registrazioni. Rimuovi cartella dalla raccolta lascia intatti i file. La cartella di registrazione attuale non può essere rimossa.

Cercare per titolo, canale o data. Riproduci / Riprendi apre il file e propone la posizione salvata, se disponibile. Durata e stato sono mostrati quando noti; i file meno recenti possono indicare Sconosciuto. Le registrazioni attive e i file aperti nel lettore integrato sono esclusi. Rinomina titolo cambia solo il titolo visualizzato, conservando nome del file, posizione e segnalibri. Aggiorna ricarica l’elenco.

Sposta nel cestino delle registrazioni trasferisce il file nel cestino dell’applicazione dentro la sua cartella di registrazione, senza liberare spazio. Mostra registrazioni eliminate rende visibili questi file. Ripristina registrazione li riporta nella cartella originale senza sovrascrivere file esistenti. In questa vista, Elimina file di registrazione li elimina definitivamente dopo conferma. Rimuovere una voce da Registrazioni programmate non elimina il file multimediale.

Tutte le cartelle delle registrazioni riunisce le cartelle configurate. Filtra per stato e ordina per data, titolo, durata o dimensione; Decrescente inverte l’ordine. Ctrl+A seleziona tutte le righe visibili; vengono mostrati conteggio e dimensione totale. Cestino, eliminazione definitiva e ripristino supportano più selezioni; riproduzione e rinomina richiedono un solo elemento. Analisi e filtri operano in background; la chiusura non annulla operazioni confermate.

Raccolta registrazioni > Esporta elenco in CSV salva l’elenco filtrato e ordinato con titolo, canale, data, durata, stato e dimensione. Non include percorsi o URL dei flussi; protegge i prefissi delle formule nei testi. Alla chiusura, la raccolta ricorda cartella, ricerca, filtro e ordinamento. Le registrazioni eliminate sono sempre nascoste alla riapertura. Le esportazioni avvengono solo su richiesta, senza rileggere i contenuti multimediali.

Nell’editor, **Salva coda** conserva nell’ordine le registrazioni rimanenti. Dalla stessa finestra si può caricare o eliminare una coda salvata. Ogni file viene verificato al proprio turno. In **Notifiche di registrazione**, scegliere una finestra, un annuncio o solo la cronologia per avvii e conclusioni riusciti. Per salvare un estratto, aggiungere un segnalibro con nome a una registrazione locale, scegliere **Salva estratto della registrazione** in Riproduzione e indicare gli estremi. Video e audio vengono salvati in un nuovo MKV in background.

### Formato di registrazione {#recording-formats}

Registrazioni > Formato di registrazione sceglie come sono salvate le registrazioni:

- Qualità del provider (copia, MKV): il flusso esattamente come trasmesso, con tutte le tracce audio e dei sottotitoli. Tutto ciò che il provider manda viene mantenuto.
- Il formato MP4 copia il video originale e codifica tutte le tracce audio in AAC con un bitrate obiettivo di 192 kbit/s per traccia. I sottotitoli e il televideo sono esclusi. Il formato MKA conserva tutte le tracce audio nella codifica originale.
- Ricodifica x264 (MKV o MP4): un file ricodificato più piccolo. Usa molto più tempo di processore.
- Solo audio (MP3 V0, FLAC, WAV, AAC M4A o Opus): solo il suono, utile per la radio.

### Registrazioni programmate {#scheduled-recordings}

Nelle registrazioni programmate, **Verifica le variazioni nella guida** cerca la trasmissione sullo stesso canale fino a sei ore prima e dopo l’inizio originale. Confronta gli orari, i margini e gli eventuali conflitti prima di confermare. Le registrazioni manuali e quelle che si ripetono a un orario fisso mantengono i loro orari. Puoi attivare un avviso dopo l’aggiornamento della guida. La ricerca di un’altra trasmissione propone anche fonti diverse allo stesso orario. Per gli account con un limite mostra le connessioni necessarie e il massimo consentito.

Nel menu contestuale di una registrazione periodica in attesa, scegliere Salta solo questa volta. Dopo la conferma viene indicata la prossima registrazione. Se una registrazione è mancata, non è riuscita o è parziale, è possibile recuperarla in un file separato finché il programma è presente nell’archivio del canale e vi è una connessione di registrazione libera.

Per registrare una trasmissione futura, scegliere Programma registrazione su una trasmissione in Visualizza EPG…, In onda ora o una riga di trasmissione nei risultati della ricerca. Programma registrazione su un canale apre la sua guida per scegliere prima la trasmissione.

Registrazioni > Registrazioni programmate… elenca ogni registrazione programmata, in corso e conclusa con orario, titolo, canale, stato e formato.

- Il tasto applicazioni o Shift+F10 su una registrazione apre il suo menu: Aggiorna, Annulla ed Elimina.
- I menu dei programmi in View EPG e In onda ora offrono Registra ogni giorno, Registra ogni settimana e Registra serie accanto a Programma registrazione. Mentre l’applicazione è aperta, una regola di serie cerca le trasmissioni future con lo stesso titolo su quel canale. Un episodio già programmato, in corso di registrazione o registrato correttamente non viene riprogrammato; numero, titolo o descrizione dell’episodio identificano le repliche.
- Si può selezionare più di una registrazione; Ctrl+A seleziona tutte le righe.
- Canc o Canc del tastierino numerico chiede conferma, poi rimuove le registrazioni selezionate. Se alcune sono ancora in corso, il programma le ferma prima.
- Escape chiude la finestra.

Le registrazioni programmate partono da sole mentre il programma gira, anche minimizzato nella barra delle applicazioni. La finestra si aggiorna da sola quando la apri e ogni volta che una registrazione inizia, finisce o viene annullata, quindi il comando Aggiorna serve di rado.

Registrazioni > Limiti di connessione per le registrazioni assegna da 1 a 64 connessioni alle registrazioni per account; 0 non impone limiti aggiuntivi. Considerare la riproduzione e gli altri dispositivi: questa opzione non rileva il limite effettivo del fornitore. La programmazione controlla il picco di connessioni simultanee delle registrazioni dello stesso account identificato. Superare il limite richiede conferma; senza un limite noto appare il consueto avviso di sovrapposizione. Se il budget è esaurito, una nuova registrazione viene rifiutata e quelle esistenti proseguono. Registrare dal buffer locale del lettore non richiede un’altra connessione al fornitore. Restano valide le protezioni esistenti per gli account con un solo flusso.

Il programma chiede conferma prima di chiudersi se ci sono registrazioni programmate ancora in attesa di iniziare, perché possono iniziare solo mentre il programma è aperto. Se lo chiudi comunque, le registrazioni in attesa non partiranno.

Un file non vuoto non basta a dimostrare che la registrazione sia riuscita. Le registrazioni interrotte sono indicate come Parziale e i file disponibili vengono conservati; un arresto volontario è indicato come Interrotta dall’utente. Gli episodi non riusciti, persi o parziali possono essere programmati per una trasmissione successiva, senza riprovare continuamente la stessa trasmissione. L’aggiornamento conserva la selezione multipla e la conferma di rimozione indica il numero delle voci interessate anche quando è selezionata solo una parte dell’elenco.

Se il salvataggio di un annullamento, di un’eliminazione o di una modifica alla ripetizione fallisce, la programmazione precedente rimane e viene mostrato un errore. Prima di salvare nuove programmazioni, viene conservata una copia separata del file illeggibile. Se anche la copia fallisce, le modifiche vengono bloccate per proteggere l’originale. Controllare spazio e permessi prima di riavviare.

In Windows, Registrazioni > Impedisci la sospensione automatica durante la registrazione è attivo per impostazione predefinita. Richiede a Windows di restare attivo durante le registrazioni, senza tenere acceso lo schermo né impedire la sospensione avviata dall’utente, per esempio chiudendo il coperchio del portatile.

Riattiva per le registrazioni pianificate (Windows) è disattivato per impostazione predefinita. Se abilitato, richiede un timer di riattivazione 60 secondi prima dell’inizio della prossima registrazione, incluso l’anticipo. L’applicazione deve restare aperta e hardware e impostazioni energetiche devono supportare questi timer. Non avvia un computer spento. Modifiche e annullamenti aggiornano il timer; l’uscita dall’applicazione lo rimuove.

Conflitti di registrazione, in Registrazioni programmate, elenca le sovrapposizioni dell’elemento selezionato, inclusi i margini. I dettagli indicano canale, alias dell’account e intervallo effettivo. Modifica orari apre l’editor esistente. La conferma offre questi dettagli e Programma comunque. Un limite noto confronta solo lo stesso account; altrimenti mostra sovrapposizioni temporali senza presumere un limite del fornitore.

Scegliere i giorni di ripetizione in Pianifica per orario, oppure in Registrazioni pianificate > Ripeti nei giorni selezionati per una registrazione in attesa che non sia una regola di serie. Senza giorni selezionati, la registrazione è singola. Alla creazione, il primo avvio deve cadere in un giorno scelto. Le ripetizioni conservano gli orari locali, i periodi notturni e i margini; gli intervalli inesistenti al cambio dell’ora vengono saltati. Tenere aperta l’applicazione. Restano validi i limiti di connessione.

Scegli Cerca un’altra messa in onda nel menu contestuale di una registrazione pianificata o nella finestra dei conflitti. La ricerca copre i prossimi 14 giorni. Un numero di episodio uguale identifica lo stesso episodio. Se coincide solo il titolo, la trasmissione è indicata come possibile replica. Verifica l’orario e i conflitti prima di confermare. Le altre occorrenze mantengono i propri orari.

Nel menu contestuale delle registrazioni programmate è possibile sospendere una regola ricorrente o una serie tra due date, entrambe incluse. La registrazione riprende dalla trasmissione successiva prevista. La sospensione si può rimuovere in anticipo. Selezionare più registrazioni future per esportarle in un unico file .ics con i rispettivi margini. All’uscita l’applicazione chiede conferma prima di interrompere una registrazione in corso e completa la scrittura dei file. Prima della conferma vengono mostrati, se disponibili, gli orari della prima registrazione che verrà saltata e della prima dopo la pausa.

Nelle registrazioni programmate, Ctrl+F filtra per titolo o canale. Scegliere tra i prossimi sette giorni, le registrazioni non riuscite o parziali e le regole sospese. Cancellare la ricerca e scegliere Tutto per mostrare l’elenco completo.

### Margine di programmazione {#schedule-padding}

Le trasmissioni raramente iniziano e finiscono esattamente in orario. Registrazioni > Margine di programmazione… fissa quanti minuti prima di una trasmissione parte una registrazione programmata, e quanti minuti dopo la sua fine continua a registrare. Le registrazioni manuali non sono toccate. I download dei replay usano gli stessi minuti: la finestra d'archivio richiesta al provider viene allargata di tanto ogni volta che il provider può fornirla, e il download viene ritentato quando il file arriva più corto del programma.

Nel menu contestuale di una registrazione pianificata scegli Margini per questa registrazione. Gli orari originali del programma vengono conservati. Per le registrazioni ricorrenti puoi applicare i margini anche alle occorrenze successive.

### Spegnere dopo le registrazioni {#shutdown-after-recordings}

Registrazioni > Spegni il computer al termine delle registrazioni spegne il computer quando ogni registrazione in corso e programmata è conclusa, utile per una registrazione notturna.

Non scatta mai mentre qualcosa sta ancora registrando o aspetta in coda. Arrivato il momento, una finestra conter alla rovescia 60 secondi; il focus è su Annulla spegnimento, così Invio o Escape la fermano, e Spegni ora non aspetta. L'opzione si spegne da sola una volta usata o annullata.

## Trasmissione {#casting}

La trasmissione manda un canale a una TV o un altoparlante della propria rete: Chromecast e altri dispositivi Google Cast, altoparlanti AirPlay, renderer DLNA e UPnP, altoparlanti Sonos, lettori Roku e Kodi.

File > Trasmetti a… esplora la rete ed elenca i dispositivi trovati, ciascuno seguito dal suo tipo. Scegliere un dispositivo e Connetti. Una volta connesso, riprodurre un canale lo manda al dispositivo. Gli altoparlanti, come AirPlay e Sonos, riproducono l'audio del canale. Scegliere di nuovo Trasmetti a… disconnette.

Il pulsante Trasmetti del lettore integrato, Lettore > Trasmetti / Connetti… (Ctrl+Shift+C) e Ctrl+C nel lettore fanno lo stesso.

Per la trasmissione, il computer e il dispositivo devono essere sulla stessa rete.

## Informazioni account {#account-info}

File > Informazioni account (Ctrl+Shift+A) mostra lo stato degli account Xtream Codes e Stalker Portal: se l'account è attivo, la sua data di scadenza e i giorni restanti, se è di prova, e quante connessioni permette e ha aperte. Gli account trovati negli indirizzi delle playlist sono elencati anch'essi.

Scegliere un account nell'elenco; i suoi dettagli compaiono nel campo di sola lettura sotto. Aggiorna richiede di nuovo al provider, e Copia dettagli mette i dettagli negli appunti. Le password non sono mai mostrate.

## Opzioni {#options}

Il menu Opzioni contiene le impostazioni del programma. Ognuna è salvata appena la si cambia.

- Lettore multimediale da usare: vedere Lettore multimediale.
- Traccia audio preferita: vedere Traccia audio preferita.
- Lingua: vedere Lingua.
- Riduci a icona nella barra delle applicazioni: vedere Barra delle applicazioni.
- Mostra il lettore con Invio: attiva, riprodurre un canale mostra la finestra del lettore integrato. Spenta, la riproduzione parte e il focus resta nell'elenco dei canali.
- Mostra l'URL del flusso: aggiunge il campo URL del flusso dopo la descrizione dell'episodio nella finestra principale.
- Controlla automaticamente gli aggiornamenti: vedere Aggiornamenti.
- Annunci automatici: scegli Nessuno, Solo errori, Eventi importanti o Stato dettagliato per il feedback automatico del giocatore e del canale. Lo stesso menu attiva o disattiva separatamente tre tipi di annunci: Riproduzione, Sottotitoli e Guida.
- Scorciatoie da tastiera: modifica la combinazione di tasti di un comando. Le scorciatoie in conflitto vengono rifiutate; riavviare il programma dopo aver salvato.
- Impostazioni di esportazione e impostazioni di importazione: salva o ripristina un backup crittografato di playlist, fonti guida, preferiti e preferenze. Conserva la password di backup; ti serve per ripristinare le credenziali del provider. L'importazione prima spiega e salva una copia di ripristino crittografata e verificata delle impostazioni attuali con una nuova password creata da te, poi chiede la password esistente del backup da importare; annullare lascia le impostazioni invariate.
- Impostazioni di riproduzione e aggiornamento: il buffer del lettore, la qualità massima del flusso, ogni quanto si aggiornano le playlist (ogni tre ore per impostazione predefinita) e la guida ai programmi, e se all'avvio del programma parte l'ultimo canale guardato.

### Lingua {#language}

Opzioni > Lingua sceglie la lingua del programma. Automatico segue la lingua di Windows o del desktop e usa l'inglese quando non c'è traduzione. Il cambio si applica completamente dopo il riavvio del programma.

Il programma è disponibile in inglese, spagnolo, arabo, portoghese brasiliano, francese, tedesco, russo, turco, italiano, polacco, hindi, cinese semplificato, giapponese, ungherese e ucraino. Correzioni e nuove lingue sono benvenute; vedere Ottenere aiuto.

### Barra delle applicazioni {#system-tray}

Quando Opzioni > Riduci a icona nella barra delle applicazioni è attiva, chiudere o minimizzare la finestra principale la nasconde nell'area di notifica invece di uscire, così le registrazioni programmate continuano. Attivare l'icona della barra per riportare la finestra. Il suo menu ha anche Ripristina, Controlli del lettore, Ferma registrazione(i) mentre qualcosa registra, ed Esci. Esci usa la stessa conferma della chiusura della finestra: ogni registrazione in attesa è indicata con l'ora locale programmata, così puoi annullare l'uscita invece di saltarla per sbaglio.

Per uscire del tutto dal programma, usare File > Esci (Ctrl+Q).

## Aggiornamenti {#updates}

Su Windows il programma può aggiornarsi da solo. Aiuto > Controlla aggiornamenti… cerca ora una nuova versione, e Opzioni > Controlla automaticamente gli aggiornamenti controlla in background di tanto in tanto.

Quando è disponibile un aggiornamento, ti vengono indicate le novità e ti viene chiesto se installarlo. Il file scaricato viene verificato prima di installare qualsiasi cosa. Da quel momento una sola finestra di aggiornamento resta sullo schermo per tutta la durata: dice cosa succede a ogni passo, offre Annulla mentre il download è in corso, rimane visibile mentre il programma si chiude e l'aggiornamento viene installato, e ti avvisa quando la nuova versione è partita. Impostazioni, preferiti e registrazioni vengono mantenuti.

Su Linux, installare il nuovo pacchetto sopra il vecchio.

Aiuto > Novità elenca le modifiche di ogni versione, dalla più recente. I titoli delle sezioni sono sempre nella tua lingua. Le note delle tre versioni più recenti compaiono nella tua lingua una volta tradotte, cosa che può avvenire poco dopo un rilascio; fino ad allora, e per le versioni precedenti, sono in inglese.

## Risoluzione dei problemi {#troubleshooting}

- Aiuto > Apri cartella dei registri apre la cartella con i file di registro del programma, incluso il registro delle importazioni della guida e un registro per registrazione.
- Aiuto > Copia registro e informazioni di debug copia negli appunti un rapporto con la versione del programma, il sistema e righe di registro recenti, pronto da incollare in una segnalazione di errore. Contiene gli indirizzi dei flussi, che possono includere l'accesso del provider; controllarlo prima di condividerlo pubblicamente.

Problemi comuni:

- Un canale non si riproduce: molti provider permettono un solo flusso per account alla volta. Fermare altra riproduzione, registrazione o download dello stesso account e riprovare.
- Un canale non ha la guida: controllare che una delle sorgenti EPG lo copra, e importare di nuovo la guida.
- La riproduzione scatta: il lettore integrato regola da solo il suo buffer. Si possono alzare internal_player_buffer_seconds e internal_player_max_buffer_seconds in iptvclient.conf per un buffer più paziente.
- Il replay dice che la trasmissione non è disponibile: probabilmente è più vecchia dell'archivio del provider.

## Scorciatoie da tastiera {#keyboard-shortcuts}

Ovunque:

- F1: aiuto su ciò che si sta usando.

Finestra principale:

- Ctrl+M: Gestione playlist.
- Ctrl+E: Gestione EPG.
- Ctrl+I: Importa EPG nel database.
- Ctrl+W: In onda ora.
- Ctrl+Shift+A: Informazioni account.
- Ctrl+D: aggiungere il canale selezionato ai preferiti, o toglierlo.
- Canc: togliere il canale selezionato dai preferiti, nella categoria Preferiti.
- Ctrl+Shift+R: avviare o fermare la registrazione del canale selezionato.
- Ctrl+Shift+D: mostrare le finestre di download dei replay.
- Ctrl+Shift+J: mostrare il lettore integrato.
- Ctrl+0: torna al canale precedente. Ctrl+H: scegli un canale guardato di recente. Ctrl+G: inserisci un numero di canale.
- Ctrl+Pag giù e Ctrl+Pag su: canale successivo e precedente nell'elenco.
- Ctrl+Shift+I: annuncia cosa è in riproduzione adesso e dopo, incluso lo stato della registrazione.
- Ctrl+Shift+P: riprodurre o mettere in pausa il lettore integrato.
- Ctrl+Shift+S: fermare il lettore integrato.
- Ctrl+Shift+C: trasmettere o connettere.
- Ctrl+Su e Ctrl+Giù: volume del lettore integrato.
- Invio: riprodurre il canale selezionato.
- Tasto applicazioni o Shift+F10: il menu del canale.
- Ctrl+Q: uscire.

Lettore integrato:

- Spazio: premere il pulsante con il focus, come Pausa.
- Ctrl+P: riprodurre o mettere in pausa.
- Ctrl+S: fermare.
- Ctrl+R: registrare.
- S: Scorri le tracce dei sottotitoli. I: Annuncia cosa sta suonando. Maiusc+S: leggi i sottotitoli ad alta voce. C: leggere il sottotitolo attuale. Pag su e Pag giù: sottotitoli precedenti e successivi.
- N e P: canale successivo e precedente. Maiusc+I: informazioni sul flusso.
- Su e Giù: volume a passi del 2%; con Ctrl, passi del 5%.
- A: traccia audio successiva.
- D: dispositivo di uscita audio.
- Ctrl+C: trasmettere.
- F11: schermo intero; Escape lo lascia.
- Ctrl+W: nascondere il lettore.
- Ctrl+Q: chiudere il lettore.

Elenchi delle sorgenti nella Gestione playlist e nella Gestione EPG:

- F2: rinominare.
- Canc: eliminare.
- Ctrl+E: modifica.

## Ottenere aiuto {#support}

Domande, segnalazioni di errori e notizie delle versioni:

- Il gruppo Telegram SerrebiProjects: https://t.me/SerrebiProjects
- Segnalazioni di errori e suggerimenti su GitHub: https://github.com/serrebidev/Accessible-IPTV-Client/issues

Aiuto > Informazioni… mostra la versione in uso e collega entrambi. Quando si segnala un problema, Aiuto > Copia registro e informazioni di debug dà i dettagli necessari per trovarlo. Aiuto > Segnala un problema su GitHub chiede un titolo e una descrizione, poi apre la pagina di nuova segnalazione di GitHub con entrambi e la versione già inseriti; accedi e premi «Create».

Se il browser non apre la segnalazione, riprovare o scegliere «Copia segnalazione» per copiare il titolo e la descrizione.

## Strumenti personali {#personal-tools}

In un elenco di preferiti con nome, selezionare un canale non disponibile e scegliere Riassocia il canale non disponibile. Cercare il sostituto e confermare la scelta. La posizione nell’elenco viene mantenuta.

Lasciare l’applicazione aperta per registrazioni programmate, promemoria e avvisi delle ricerche salvate. Promemoria e avvisi di ricerca non riattivano il computer. Le registrazioni possono richiedere un timer di riattivazione in Windows se è abilitata l’opzione descritta in Registrazioni programmate.

- Registrazioni > Programma per orario funziona senza guida. Inserisci l'ora locale come AAAA-MM-GG HH:MM e scegli l'occorrenza durante il cambio dell'ora. Modifica orari cambia una registrazione in attesa o la fine di una in corso. Confermare i conflitti di connessione come descritto in Registrazioni programmate; durata massima di sette giorni.
- Nella riproduzione su richiesta, Ctrl+Left/Right sposta di 10 secondi, Ctrl+Shift+Left/Right di 60 secondi, Ctrl+T apre il salto temporale e T annuncia tempo trascorso, totale e rimanente. I tasti sono configurabili. Il flusso deve consentire gli spostamenti e avere durata nota; la diretta non cambia.
- Visualizza > Elenchi di preferiti gestisce fino a 50 elenchi con nome e 2000 canali ciascuno, separati dai preferiti originali. Seleziona un canale prima di aprire la finestra per aggiungerlo. Sposta su/giù o Ctrl+Up/Down cambia l'ordine. I canali mancanti restano elencati ma non vengono riprodotti finché non tornano disponibili.
- Visualizza > Ricerche programmi salvate conserva fino a 30 ricerche nei titoli o nelle descrizioni, su tutti i canali, quello selezionato o una copia dei canali di un elenco di preferiti. Dopo gli import della guida e ogni 15 minuti esamina i prossimi 14 giorni. Mostra fino a 500 risultati per ricerca; restringi quelle troncate. Le impostazioni degli annunci regolano i nuovi risultati, dai quali puoi creare promemoria o registrazioni.
- L'esportazione cifrata include anche programmazioni, promemoria e cronologia di ricerca, ma non i file multimediali. L'importazione mostra il numero di elementi sostituiti e chiude l'app: riaprila per completare. Prima termina registrazioni e download. Le registrazioni passate o già avviate non ripartono. I vecchi backup sostituiscono solo le impostazioni, mantenendo programmazioni e promemoria locali. Prima dell'importazione, una copia di ripristino crittografata e verificata delle impostazioni attuali viene salvata con la sua nuova password; solo allora scegli il backup e inserisci la sua password esistente. Le password vuote o non corrispondenti possono essere corrette e riprovate, oppure annullate senza modificare le impostazioni.

Visualizza > Cronologia notifiche conserva le ultime 200 notifiche accodate nella sessione corrente. Selezionare una voce per leggerne i Dettagli; Aggiorna ricarica l’elenco e Copia dettagli copia il testo. Le credenziali riconoscibili negli URL e nelle righe di autenticazione sono mascherate nella cronologia e nel testo copiato. Ciò non garantisce che qualsiasi messaggio sia privo di dati privati. Cancella cronologia richiede conferma. La cronologia scompare alla chiusura; i file di registro esistenti restano invariati.

Il salvataggio di promemoria e cronologia delle ricerche, la cifratura dei backup e le relative operazioni sui file avvengono in background. Un errore di scrittura conserva i dati precedenti. Le voci con stato non valido vengono ignorate dopo aver conservato il file originale; se ciò non riesce, le modifiche vengono bloccate. L’indice delle registrazioni ha lo stesso limite di dimensione in lettura e scrittura; un sostituto troppo grande non sovrascrive quello precedente.
