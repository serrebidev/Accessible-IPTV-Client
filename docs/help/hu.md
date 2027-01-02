<!--
Az Accessible IPTV Client felhasználói útmutatója, magyarul. Ez a fordítás
az angol referenciafájl alapján készült.

Megjegyzések a fordítóknak:
- Más nyelvű fordításhoz másolja ezt a fájlt a docs/help/<nyelvi kód>.md
  útvonalra (például hu.md néven), majd fordítsa le a szöveget. A program a
  kezelőfelület nyelvéhez tartozó útmutatót jeleníti meg; ha ilyen fájl nem
  érhető el, az angol változatot használja.
- Minden {#topic-id} azonosítót pontosan, változtatás nélkül meg kell őrizni.
  A környezetérzékeny F1-súgó ezek alapján nyitja meg a megfelelő szakaszt.
  Csak az azonosító előtti címszöveget fordítsa le.
- A még le nem fordított szakasz elhagyható. Ha a felhasználó a program
  megfelelő részén F1-et nyom, az adott témakör angol szövege jelenik meg.
- A menüpontok és gombok elnevezése egyezzen meg a lefordított kezelőfelület
  szóhasználatával, hogy a felhasználó könnyen megtalálja a leírt elemeket.
- Az összetartozó sorok tetszés szerint tördelhetők. Az üres sor új bekezdést
  kezd, a „- ” karakterekkel induló sorok pedig felsorolási pontok.
-->

# Az Accessible IPTV Client felhasználói útmutatója {#user-guide}

Az Accessible IPTV Client az IPTV-szolgáltatók által kínált élő televízió- és rádióadások, valamint igény szerinti videótartalmak lejátszására szolgál. Kifejezetten billentyűzettel és képernyőolvasóval történő használatra tervezték. Együttműködik többek között az NVDA, a JAWS, a Narrátor és az Orca képernyőolvasókkal; emellett a különösen nagy lejátszási listákat és műsorújságokat is hatékonyan kezeli.

Ez az útmutató a program minden részét ismerteti. Ha bárhol megnyomja az F1 billentyűt, a súgó közvetlenül az éppen használt kezelőelemhez, párbeszédablakhoz vagy funkcióhoz tartozó szakaszt nyitja meg, amennyiben ahhoz külön témakör készült.

## Az útmutató használata {#using-help}

Az útmutató ablakában a Tab billentyűvel az alábbi négy terület között lépkedhet:

- Témakörök: a súgó fejezeteinek és szakaszainak listája. Ha a nyílbillentyűkkel másik témakörre lép, az útmutató szövege automatikusan a kijelölt részhez ugrik. Az Enter megnyomásával közvetlenül a szöveghez léphet.
- Az útmutató szövege: a teljes súgó egyetlen, csak olvasható dokumentumban. A tartalom a nyílbillentyűkkel vagy a képernyőolvasó folyamatos felolvasási parancsával olvasható; a szöveg más dokumentumokhoz hasonlóan kijelölhető és másolható.
- Keresés: írjon be egy szót vagy kifejezést, majd az Enter megnyomásával ugorjon annak következő előfordulására.
- Bezárás.

Az útmutató ablakában használható fontosabb billentyűparancsok:

- Ctrl+F: a Keresés mezőre lép.
- F3: a következő találatra ugrik. Shift+F3: az előző találatra lép vissza.
- F1: visszatér ehhez a súgószakaszhoz.
- Escape: bezárja az útmutatót, majd visszaállítja a fókuszt arra az elemre, ahonnan megnyitotta.

Az F1 környezetérzékenyen működik. Ha egy menüponton, párbeszédablakban, a beépített lejátszóban vagy a főablak valamely kezelőelemén nyomja meg, az útmutató az adott elemhez tartozó szakaszt nyitja meg. Ha az adott funkcióhoz még nem készült külön súgórész, az útmutató az elején nyílik meg. A Súgó > Felhasználói útmutató menüpont minden esetben a dokumentum elejét jeleníti meg.

A súgó a program része, ezért internetkapcsolat nélkül is használható. Ha az aktuális felületi nyelvhez rendelkezésre áll fordítás, azon a nyelven jelenik meg; ellenkező esetben az angol változatot használja.

## Első lépések {#getting-started}

1. Nyissa meg a Fájl > Lejátszási lista kezelése (Ctrl+M) ablakot, majd adja hozzá a szolgáltatója által biztosított forrást: a számítógépen található M3U-lejátszási listát, internetes M3U-címet, Xtream Codes-fiókot vagy Stalker Portal-fiókot. Ezután nyomja meg az OK gombot. A csatornák betöltése a háttérben történik.
2. Ha a szolgáltató műsorújságot (EPG-t) is biztosít, annak címét vegye fel a Fájl > Műsorújság kezelése (Ctrl+E) ablakban. Xtream Codes-fiók használatakor ezt a program automatikusan is elvégezheti.
3. A Fájl > Műsorújság importálása az adatbázisba (Ctrl+I) paranccsal importálja a műsorújságot. A folyamat a háttérben fut, befejezéséről a program értesítést jelenít meg.
4. Válasszon kategóriát, jelölje ki a kívánt csatornát, majd a lejátszás megkezdéséhez nyomja meg az Enter billentyűt.

A program a munkamenetek között is megőrzi a lejátszási listákat, a műsorújság-forrásokat és a beállításokat, ezért ezeket rendszerint csak egyszer kell megadnia.

## A főablak {#main-window}

A főablakban böngészhet a csatornák között és indíthatja el a lejátszást. A Tab billentyűvel az alábbi sorrendben haladhat a kezelőelemek között, a Shift+Tab billentyűkombinációval pedig visszafelé lépkedhet:

1. Lejátszási lista nézete: meghatározza a böngészni kívánt listát vagy listákat.
2. Kategóriák: a csatornacsoportok listája.
3. Keresés: a csatornalista szűrésére szolgáló mező.
4. Csatornák: a kiválasztott kategória csatornái vagy a keresés eredményei.
5. Epizódleírás: a kijelölt csatornán éppen adásban lévő műsor adatai.
6. Az adás URL-címe: a kijelölt csatorna lejátszási címe. Ez a mező csak akkor jelenik meg, ha a Beállítások > Az adás URL-címének megjelenítése beállítás engedélyezve van.

Az utolsó kezelőelem után a Tab ismét az elsőre lép.

Linuxon az útmutatóban említett menük az ablak tetején található Menü gomb megnyomásával nyithatók meg.

### Lejátszási lista nézete {#playlist-view}

Ha több listát is beállított, a Lejátszási lista nézete mezővel szabályozhatja, melyekből származzanak a megjelenő kategóriák és csatornák. Választhatja az Összes lejátszási lista lehetőséget, vagy kijelölhet egyetlen listát. A nyílbillentyűkkel végighallgathatja a lehetőségeket anélkül, hogy a megjelenő csatornák megváltoznának. A választást az Enter megnyomásával vagy a Tab billentyűvel történő továbblépéssel érvényesítheti; az Escape visszaállítja a korábbi választást. Egérrel történő kiválasztáskor a nézet azonnal megváltozik. A program megjegyzi az érvényesített választást.

### Kategóriák {#categories}

A Kategóriák lista a lejátszási listák csatornacsoportjait sorolja fel. Első eleme az Összes csatorna, ezt pedig – ha már megjelölt legalább egy kedvenc csatornát – a Kedvencek követi. Minden sor a hozzá tartozó csatornák számát is jelzi.

- A Fel és Le nyílbillentyűvel a csatornalista módosítása nélkül lépkedhet a kategóriák között, így előbb végighallgathatja azok nevét.
- Az Enter megnyitja a kijelölt kategóriát, majd a fókuszt a csatornalistára helyezi.
- A Tab szintén megnyitja a kiválasztott kategóriát, ezután a Keresés mezőre lép.
- A Bal nyílbillentyű összecsukja, a Jobb nyílbillentyű pedig kibontja az alcsoportokat tartalmazó kategóriákat.

### Keresés {#search}

A Keresés mezőbe írja be a csatorna nevét vagy annak egy részét, majd nyomja meg az Enter vagy a Tab billentyűt. A teljes kategória megjelenítéséhez törölje a keresőkifejezést, és nyomja meg az Entert. Ha az éppen sugárzott műsort a címe alapján keresi, a Ctrl+W billentyűkombinációval nyissa meg a Most adásban ablakot, majd írja be a címet a Szűrő mezőbe.

### A csatornalista {#channel-list}

A csatornalista a kiválasztott kategória csatornáit vagy a keresés találatait jeleníti meg.

- Az Enter elindítja a kijelölt csatorna lejátszását.
- Az Alkalmazásgomb, a Shift+F10 vagy a jobb egérgomb megnyitja a csatorna helyi menüjét. Innen érhető el a Lejátszás, a Hozzáadás a kedvencekhez vagy Eltávolítás a kedvencekből, a Rögzítés vagy Rögzítés leállítása, a Felvétel ütemezése, a Műsorújság megtekintése…, továbbá archívummal rendelkező csatornáknál a Műsorarchívum.
- A Ctrl+D hozzáadja a kijelölt csatornát a kedvencekhez, illetve eltávolítja onnan. A Kedvencek kategóriában a Delete billentyűvel is eltávolíthatja a kijelölt csatornát.
- A Ctrl+Shift+R megkezdi a kijelölt csatorna rögzítését; ismételt megnyomása leállítja azt.
- A Ctrl+G megnyomása után csatornaszámot adhat meg a kívánt adás elindításához. A Ctrl+0 az előző csatornára vált, a Ctrl+H pedig megnyitja a Legutóbb lejátszott csatornák listáját.
- A Ctrl+Shift+I a fókusz áthelyezése nélkül bemondja az aktuális csatorna nevét, a jelenlegi és a következő műsor címét, kezdési és befejezési idejét, valamint a rögzítés állapotát.

A „(kedvenc)” jelölés a csatornanév után olvasható, kivéve magában a Kedvencek kategóriában. Ha a műsorújság tartalmazza az aktuális adás adatait, a sorban a műsor címe és időpontja is megjelenik. Az Összes csatorna kategóriában a név szerinti keresés a műsorújságból is adhat találatokat. Ezekben a sorokban a csatorna neve után a műsor címe, majd kezdési és befejezési ideje olvasható.

### Epizódleírás és az adás URL-címe {#episode-description}

A csatornalistából a Tab az Epizódleírás mezőre lép. Itt olvasható a kijelölt csatornán éppen futó adás kezdési és befejezési ideje, leírása, valamint az utána következő műsor címe és időpontja. A Shift+Tab közvetlenül visszalép a csatornalistára. A mező tartalma a kijelölt csatorna változásakor automatikusan frissül.

Ha engedélyezte a Beállítások > Az adás URL-címének megjelenítése lehetőséget, az Epizódleírás után egy további Tab megnyomásával érhető el a mező. Ez az adás lejátszási címét mutatja, amely például hibajelentés készítésekor lehet hasznos. A legtöbb felhasználónak nincs szüksége ennek állandó megjelenítésére.

## Kedvencek {#favorites}

A Kedvencek segítségével a leggyakrabban használt csatornákat egy helyen érheti el. Egy csatorna hozzáadásához nyomja meg a Ctrl+D billentyűkombinációt, használja a helyi menü megfelelő parancsát, vagy válassza a Nézet > Hozzáadás a kedvencekhez lehetőséget. A kedvencnek jelölt csatornák a kategórialista elején található Kedvencek csoportba kerülnek; a Nézet > Ugrás a kedvencekhez paranccsal közvetlenül oda léphet.

Egy kedvenc eltávolításához jelölje ki a csatornát, majd nyomja meg ismét a Ctrl+D billentyűkombinációt, vagy a Kedvencek kategóriában használja a Delete billentyűt.

A program a kedvenceket a szolgáltató és a csatorna alapján azonosítja, nem pedig az adás internetes címe szerint. Ennek köszönhetően egy lejátszási lista frissítése után is megmaradnak. A program a kedvencekhez nem ment fiókadatokat.

A Nézet > Kedvenclisták… paranccsal több, külön elnevezett csatornalistát is létrehozhat. Ezek kezelését a Lejátszás, ütemezés és biztonsági mentés című szakasz ismerteti. A Nézet > Legutóbb lejátszott csatornák menüpont a korábban hallgatott vagy nézett adók listáját nyitja meg. A Nézet > Előző csatorna (Ctrl+0) paranccsal visszatérhet ahhoz, amelyet közvetlenül a jelenlegi előtt választott.

A „Kedvenclisták” ablakban jelölje ki az átvinni kívánt listát, majd nyomja meg a „Kedvenclista exportálása…” gombot. A fájl megőrzi a csatornák sorrendjét. Lejátszási címek és bejelentkezési adatok nem kerülnek bele. A másik gépen a „Kedvenclista importálása…” gombbal nyissa meg a fájlt. Az előnézetben ellenőrizheti a párosításokat. Ha egy állomáshoz több találat tartozik, a „Csatorna kiválasztása…” gombbal adhatja meg a megfelelő forrást. Ha később szeretne dönteni, válassza az „Egyelőre hozzárendelés nélkül” lehetőséget. Az állomás így is a helyén marad. A felajánlott listanevet megtarthatja, ha még nem foglalt.

## Igény szerinti videó {#video-on-demand}

A Nézet > Igény szerinti videó (filmek és sorozatok) paranccsal az élő csatornák helyett a szolgáltató film- és sorozatkínálata jelenik meg. A kategóriák neve a Filmek vagy Sorozatok megjelöléssel kezdődik; ezt a szolgáltató által megadott kategórianév követi. Sorozat kiválasztásakor az epizódok évad- és epizódsorrendben jelennek meg. Film vagy epizód lejátszásához nyomja meg az Enter billentyűt.

A Nézet > Élő TV és műsorarchívum paranccsal visszatérhet az élő csatornákhoz. A nézetváltáskor a keresőmező tartalma törlődik.

Az igény szerinti videók Xtream Codes-fiókkal érhetők el a legmegbízhatóbban, mivel ez a fióktípus pontos adatokat szolgáltat a szolgáltató kínálatáról. Egyszerű M3U-lejátszási listák esetén a program a csoportnevek és az epizódszámozás alapján ismeri fel a filmeket és a sorozatokat.

A beépített lejátszó megjegyzi a videótárból elindított filmek és sorozatepizódok lejátszási pozícióját. A következő megnyitáskor három lehetőség közül választhat: a Folytatás a mentett időponttól indítja el a műsort; a Lejátszás az elejétől törli a korábbi pozíciót, és elölről indítja a lejátszást; a Mégse megőrzi a mentést, és nem váltja le a jelenlegi adást. Az Escape és az ablak bezárása szintén megszakítja a műveletet. Az első 30 másodpercben, illetve a befejezés közelében nem készül folytatási pont. A program legfeljebb 200 tételt őriz meg; a használathoz a forrásnak és a beépített lejátszónak egyaránt támogatnia kell az időpontra ugrást. Külső lejátszókra és archív műsorokra ez a lehetőség nem terjed ki.

A Nézet > Folytatásra váró tartalmak… ablakban a főablakban kiválasztott lejátszási listától függetlenül tekintheti át a mentett bejegyzéseket, a legutóbb lejátszott tartalmakkal kezdve. Minden sorban a cím, a lejátszási pozíció, a legutóbbi lejátszás dátuma és időpontja (helyi idő szerint), valamint az elérhetőség ellenőrzésének eredménye szerepel. Korábbi mentésnél előfordulhat, hogy a cím még nem áll rendelkezésre. A Folytatás gomb vagy az Enter ellenőrzi a kijelölt tartalmat, majd megkérdezi, folytatja-e a lejátszást. Az Elérhetőség ellenőrzése ugyanazt a vizsgálatot lejátszás nélkül végzi el. A hálózati műveletek a háttérben futnak; az ablak közben bezárható. Az ellenőrzés önmagában nem nyit műsorfolyamot.

Az Elérhető állapot azt jelenti, hogy a tartalom egyértelműen azonosítható az aktuális kínálatban; a tényleges lejátszás sikerét nem garantálja. A Nem érhető el vagy nem azonosítható egyértelműen jelzés eltávolított tételre, hiányzó fiókra vagy bizonytalan egyezésre is utalhat. Hálózati hiba esetén külön üzenet jelzi, hogy az ellenőrzés nem sikerült; ebből nem következik, hogy a tartalmat eltávolították. A program egyik esetben sem törli automatikusan a mentett pozíciót. Ha a lejátszási listák az ellenőrzés közben megváltoztak, nyissa meg újra az ablakot. Folytatáshoz válassza a beépített lejátszót, és szakítsa meg az esetleges átküldést.

A Mentett pozíció törlése gombbal vagy a Delete billentyűvel egyetlen bejegyzést távolíthat el; az Összes mentett pozíció törlése a kiválasztott típushoz tartozó valamennyi bejegyzést eltávolítja. Mindkét művelet megerősítést kér, és kizárólag a folytatási adatokat érinti: a szolgáltatói tartalmakat és a felvett fájlokat nem törli. Ha az érintett film éppen lejátszás alatt áll, a program nem hozza létre újra a törölt pozíciót; annak megjegyzése a tartalom következő indításakor válik ismét aktívvá.

Xtream Codes-fióknál a program a szolgáltató film- vagy epizódazonosítóját a beállított fiókhoz és a tartalom típusához kapcsolja; sorozatnál annak azonosítóját is figyelembe veszi. Így egy megváltozott lejátszási cím önmagában nem teszi elérhetetlenné az új rendszerben mentett pozíciót. Azonos cím alapján nem társít eltérő tartalmakat. A szolgáltatói azonosító lecserélése vagy újrafelhasználása, illetve a fiók eltávolítása és újbóli felvétele továbbra is befolyásolhatja az egyezést. Egyszerű M3U-listánál megbízható tartalomazonosító hiányában a program a pontos URL-címre és – ha rendelkezésre áll – a forrás azonosítójára támaszkodik; megváltozott címhez nem rendeli hozzá találomra a korábbi mentést.

A régi, kizárólag URL-alapú mentések megmaradnak. Xtream-tartalom ismételt megnyitásakor a pontos korábbi egyezés alapján átkerülhetnek az új azonosításhoz; már megváltozott cím alapján ez nem végezhető el biztonságosan. A korábban forráshoz nem kapcsolt M3U-mentést a program nem rendeli önkényesen valamelyik listához. Régi sorozatepizód esetén szükség lehet annak megnyitására az eredeti sorozatból: az alkalmazás nem tölti le minden sorozat összes epizódját pusztán a mentés megkereséséhez. A tárolt előzmények a címet, az időadatokat és a visszakereséshez szükséges korlátozott azonosítókat tartalmazzák; műsor-URL-címeket és bejelentkezési adatokat nem mentenek. A beállítások titkosított exportjába ezek az adatok is bekerülnek.

A Lejátszó > A következő epizód automatikus lejátszása beállítás alapértelmezés szerint ki van kapcsolva. Ha engedélyezi, egy sorozatepizód szabályos befejezése után 10 másodperces visszaszámlálás indul a következő azonosított epizód lejátszása előtt. A Lejátszás most azonnal elindítja, a Mégse vagy az Escape pedig megszakítja az automatikus folytatást. Kézi leállítás vagy idő előtti lejátszási hiba nem indítja el a következő részt. Ha közben másik tartalomra vált vagy megváltozik a lejátszási lista, a korábbi folytatási kérés érvényét veszti. Egyértelműen azonosítható következő epizód hiányában a lejátszás véget ér.

A beépített lejátszó Lejátszás > Előző epizód (Ctrl+PageUp) és Következő epizód (Ctrl+PageDown) parancsával kézzel válthat az aktuális sorozat részei között. A billentyűkombinációk módosíthatók. A keresés közben a jelenlegi tartalom lejátszása folytatódik; ha a szomszédos rész nem érhető el vagy nem azonosítható egyértelműen, a program nem vált. Másik tartalom elindítása vagy a lejátszási lista megváltozása érvényteleníti a korábbi keresést.

A Folytatásra váró tartalmak ablak Típus mezőjében az Igény szerinti videó és a Felvételek között választhat. A helyi felvételek pozícióit a program külön tárolja. Ellenőrzésükkor kizárólag a beállított felvételi mappákban keres, a háttérben; a fájlnak az elérési út és a tárolt fájljellemzők alapján is egyeznie kell. Hiányzó vagy lecserélt fájlt nem indít el. A pozíciók törlése és az összes bejegyzés eltávolítása mindig csak a kiválasztott típusra vonatkozik.

## Lejátszási lista kezelése {#playlist-manager}

A Fájl > Lejátszási lista kezelése (Ctrl+M) ablakban a beállított források jelennek meg. Megnyitásakor a fókusz ezek listájára kerül.

- Fájl hozzáadása: a számítógépen tárolt M3U- vagy M3U8-formátumú lejátszási lista felvétele.
- URL hozzáadása: egy internetes M3U-lejátszási lista címének megadása.
- Xtream Codes hozzáadása: fiók beállítása.
- Stalker Portal hozzáadása: MAG-portálfiók felvétele.

A listában kijelölt forrás helyi menüjét az Alkalmazásgombbal vagy a Shift+F10 billentyűkombinációval nyithatja meg; innen érhető el az URL másolása, az Átnevezés (F2) és a Törlés (Delete). A forráshoz megadott név kizárólag azonosításra szolgáló címke; magát a forrást nem módosítja.

A helyi menü Frissítés parancsa (F5) ismét lekéri a kijelölt lejátszási listát, majd betölti annak csatornáit; a művelet befejezéséről értesítés jelenik meg. Új forrás esetén előbb az OK gombbal mentse a beállításokat. Az alkalmazás indításkor, majd háromóránként automatikusan is elvégzi a frissítést. A parancs csak a kijelölt listákra vonatkozik, a többi forrás csatornái változatlanok maradnak. Valamennyi elem kijelöléséhez nyomja meg a Ctrl+A billentyűkombinációt.

A módosítások mentéséhez nyomja meg az OK gombot, elvetésükhöz pedig a Mégse gombot. Mentés után a csatornák újratöltődnek.

### Xtream Codes-fiókok {#xtream-codes}

Xtream Codes-fiók beállításához a szolgáltatótól kapott kiszolgálócímre, felhasználónévre és jelszóra van szükség. A név mezőben tetszőleges elnevezést adhat a fióknak. Ha bejelölve hagyja az XMLTV-URL automatikus hozzáadása jelölőnégyzetet, a program a szolgáltató műsorújság-forrását is felveszi a Műsorújság kezelése ablakba.

Az Xtream Codes-fiókok ezenfelül hozzáférést biztosíthatnak igény szerinti videókhoz és – ha a szolgáltató támogatja – műsorarchívumhoz. A fiók állapota a Fájl > Fiókadatok menüpontban tekinthető meg.

### Stalker Portal-fiókok {#stalker-portal}

Stalker Portal-fiók beállításához meg kell adni a portál címét, valamint a szolgáltatónál regisztrált MAC-címet. Egyes portálok felhasználónevet és jelszót is kérnek. A Véletlenszerű MAC-cím generálása lehetőség új címet hoz létre; ezt csak akkor használja, ha a szolgáltató kifejezetten arra kéri, hogy Ön válasszon MAC-címet. Ha bejelöli az „A szolgáltató XMLTV-forrásának automatikus hozzáadása, ha elérhető” lehetőséget, a program felveszi a portál műsorújság-forrását, ha az rendelkezésre áll.

## Műsorújság (EPG) {#epg}

A műsorújság, más néven EPG, megmutatja, hogy az egyes csatornákon éppen melyik műsor van adásban, és mi következik utána. Az adatok a szolgáltató vagy más forrás által közzétett XMLTV-fájlokból származnak. A program ezeket egy helyi adatbázisba importálja, majd többek között az Epizódleírás mezőben, a Most adásban és a Műsorújság megtekintése… ablakban, továbbá a műsorarchívum listáiban és a keresések során használja fel.

A Nézet > Műsorújság hozzárendelése paranccsal kiválaszthatja, melyik műsorújság-csatorna tartozzon a kijelölt élő csatornához. Keressen név vagy műsorújság-azonosító alapján, jelölje ki a megfelelő elemet, majd nyomja meg az OK gombot. Az Automatikus párosítás használata gomb törli a kézi hozzárendelést. A program lejátszási listánként, illetve szolgáltatónként külön őrzi meg a választást, és a műsorcímek megjelenítésekor, a műsorújságban, kereséskor és időzítéskor is alkalmazza. Ha egy importálás után a kiválasztott azonosító már nem szerepel a műsorújságban, a műsoradatok nem jelennek meg, amíg nem módosítja a hozzárendelést, vagy nem állítja vissza az automatikus párosítást.

### Műsorújság kezelése {#epg-manager}

A Fájl > Műsorújság kezelése (Ctrl+E) ablakban a beállított műsorújság-források jelennek meg.

- Fájl hozzáadása: a számítógépen tárolt XMLTV-fájl (.xml vagy .xml.gz) felvétele.
- URL hozzáadása: internetes XMLTV-műsorújság címének megadása.

Az alapértelmezés szerint bejelölt „Az egyes lejátszási listákban megadott műsorújság használata is” lehetőség engedélyezi a forrásokhoz tartozó adásrendek automatikus importálását. Számos lista az első sorában hivatkozik erre az adatforrásra; a program a kézzel felvett műsorújságokat is betölti, az ismétlődő tételeket azonban csak egyszer dolgozza fel.

A kijelölt forrás helyi menüjét az Alkalmazásgombbal vagy a Shift+F10 billentyűkombinációval nyithatja meg; innen érhető el az URL másolása, az Átnevezés (F2) és a Törlés (Delete). A módosítások megőrzéséhez nyomja meg az OK gombot.

### A műsorújság importálása {#import-epg}

A Fájl > Műsorújság importálása az adatbázisba (Ctrl+I) letölti valamennyi beállított forrás adatait, majd betölti őket a helyi műsorújság-adatbázisba. A művelet a háttérben fut, így közben tovább nézhet műsort vagy böngészhet a programban. A folyamat befejezéséről a program értesíti. Nagy méretű műsorújságok feldolgozása több percig is tarthat.

Ha csak a források egy részét sikerül feldolgozni, a kézzel indított importálás végén a program közli, hány forrásból töltötte be sikeresen a műsoradatokat. Sikertelen feldolgozás esetén nem írja felül az adott forrás korábban tárolt adatait a hiányosan beolvasottakkal. A régebbi adatok azonban már elavultak lehetnek.

A program időnként automatikusan, külön értesítés nélkül is frissíti a műsorújságot. A csatornákat a műsorújság-azonosító és a csatornanév alapján társítja az adatokhoz; a névegyeztetés az ország- és minőségjelölések szokásos eltéréseit is figyelembe veszi.

Ha egy importált műsorújság adatai nem jelennek meg valamely csatornánál, ellenőrizze, hogy a beállított forrás valóban tartalmazza-e az adott csatornát, majd futtassa újra az importálást. A folyamat részletes naplót készít; ezzel kapcsolatban lásd a Hibaelhárítás című részt.

### Most adásban {#whats-on-now}

A Fájl > Most adásban (Ctrl+W) ablak az összes csatorna aktuális műsorát felsorolja „műsorcím – csatornanév” formában.

- Betűk begépelésével az első olyan műsorra ugorhat, amelynek címe a beírt karakterekkel kezdődik.
- A Tab a Szűrő mezőre lép; itt a listát műsorcím vagy csatornanév alapján szűkítheti.
- Az Enter vagy a Lejátszás gomb elindítja az adott csatornát.
- A Felvétel ütemezése paranccsal, illetve az adott műsor helyi menüjéből beállíthatja annak rögzítését.
- Az Escape bezárja az ablakot.

Ha arra kíváncsi, mit sugároznak a csatornák egy adott időpontban, válassza a Fájl menü vagy a Most adásban ablak Műsorújság időpont szerint parancsát. A kívánt időpontot ÉÉÉÉ-HH-NN ÓÓ:PP formátumban, a számítógép helyi ideje szerint adja meg. A Csatornák mezőben az Összes csatorna, a Kedvencek és a saját kedvenclistái közül választhat. Nyomja meg a Műsorok megjelenítése gombot. A találatokban a csatorna neve után a műsor címe, majd kezdési és befejezési ideje következik. A Felvétel ütemezése paranccsal beállíthatja a kijelölt adás rögzítését. Az Értesítés kérése műsorkezdés előtt… gombot a még el nem kezdődött adásoknál használhatja.

A „Műsorújság időpont szerint” ablakban jelöljön ki egy adást, majd nyomja meg a „Műsoradatok…” gombot. A „Részletek” szövegmezőben elolvashatja a műsor leírását, valamint az epizód címét és számát, ha a szolgáltató megadta ezeket az adatokat. Az Escape billentyűvel visszatérhet a kijelölt sorra.

### Csatorna műsorújsága (Műsorújság megtekintése) {#channel-epg}

A Műsorújság megtekintése… parancs a csatorna helyi menüjében érhető el. Megnyitásakor a program a jelenleg futó műsortól kezdve a műsorújságban szereplő legkésőbbi adásig sorolja fel az adott csatorna műsorait. A lista első eleme az éppen adásban lévő műsor.

- A Tab a lista és a kijelölt műsor leírása között vált.
- A műsor kijelölése után az Alkalmazásgomb vagy a Shift+F10 megnyomásával érhető el a Felvétel ütemezése parancs.
- Az Escape bezárja az ablakot.

Ha jelzést szeretne kapni egy közelgő adásról, válassza az Értesítés kérése műsorkezdés előtt… parancsot. A parancs a csatorna műsorújságából és a keresési találatokból is elérhető. A Most adásban és a Műsorújság időpont szerint ablakban szintén használhatja, ha a kijelölt adás még nem kezdődött el. Az értesítést a műsorkezdés előtt 0–120 perccel kérheti; az alapértelmezett érték 5 perc. A 0 azt jelenti, hogy a program a kezdéskor értesít. A Mégse nem hoz létre új beállítást. Ugyanahhoz a csatornához és kezdési időponthoz ismételten megadott érték a meglévő bejegyzést frissíti.

A Felvételek > Értesítések műsorkezdés előtt… ablakban áttekintheti a műsorok kezdési időpontját, azt, hogy hány perccel korábban kért értesítést, valamint az egyes bejegyzések állapotát. A kijelölt, még el nem kezdődött műsornál az Értesítés kérése műsorkezdés előtt… gombbal vagy az Enter billentyűvel módosíthatja a figyelmeztetés időzítését. A Törlés gomb és a Delete billentyű egyetlen bejegyzést távolít el; az Összes értesítés törlése valamennyi tételt törli. Mindkét művelet megerősítést kér. A Frissítés gomb újra megjeleníti az aktuális adatokat. Legfeljebb 500 bejegyzés tárolható; a korábbi figyelmeztetések előzményei nem szorítják ki a még várakozó műsorokat. A törlés sem a felvételeket, sem azok ütemezését nem módosítja.

Amikor elérkezik az értesítés időpontja, egy párbeszédablak közli a műsor címét, a csatornát és a kezdés helyi idő szerinti dátumát, valamint időpontját. A Csatorna megnyitása választás csak kifejezett kérésre indítja el az adást; a Bezárás és az Escape érintetlenül hagyja a lejátszást. A program mindig az aktuális lejátszási listából próbálja egyértelműen azonosítani a csatornát, nem tárolt műsor-URL-címet nyit meg. Más párbeszédablak fölött nem jelenít meg új figyelmeztetést: arra az ablak bezárása után kerülhet sor, amennyiben a műsor még nem ért véget.

A beállított értesítések a program újraindítása után is megmaradnak, megjelenítésükhöz azonban az alkalmazásnak futnia kell. A rendszertálcán működő példány is értesít; a bezárt program nem indul el önállóan, és a funkció nem ébreszti fel az alvó számítógépet. Visszatéréskor a már elkezdődött, de még folyamatban lévő műsorról megjelenhet a figyelmeztetés; a befejeződött adásokhoz tartozó bejegyzések lejárnak. Az alkalmazás a teljes kilépés előtt figyelmeztet, ha még vannak értesítésre váró műsorok. A frissítés vagy a rendszer által kikényszerített bezárás esetén ez a kérdés elmaradhat.

A műsorkezdési értesítés nem ütemez felvételt. Rögzítéshez válassza a helyi menüben a **Felvétel ütemezése** parancsot. A program az értesítéseket külön fájlba menti, a lejátszási címek és a jelszavak nélkül. A **Beállítások exportálása…** paranccsal készített teljes, titkosított biztonsági mentés az értesítéseket is tartalmazza. Ha a program a jelzés megjelenítése és az állapot mentése között leáll, újraindításkor ugyanarról a műsorról ismét értesítheti.

A műsorkezdési értesítés ablakában az Újabb értesítés 5 perc múlva gombbal elhalaszthatja a jelzést. A műsor kezdete előtt az Értesítés a műsor kezdetekor lehetőség is elérhető. A program menti a választást, amely újraindítás után is érvényben marad; az új értesítési időpontnak a műsor befejezése elé kell esnie. A Bezárás az aktuális jelzést nyugtázza. Az értesítéshez a programnak futnia kell; a funkció nem ébreszti fel a számítógépet.

A műsor helyi menüjében, illetve egy kijelölt műsorkezdési értesítésnél az Exportálás naptárba… paranccsal .ics-fájlt készíthet. Ezt egy naptáralkalmazásba importálhatja. A fájl a címet, a csatornát, valamint a kezdési és befejezési időpontot tartalmazza. Az időpontok UTC szerint szerepelnek benne; a naptár a saját időzónájának megfelelően jelenítheti meg őket. Az exportálás nem ütemez felvételt vagy számítógép-ébresztést, és nem indít lejátszást.

Az **Értesítések műsorkezdés előtt** ablakban az **Időpontváltozások áttekintése…** gombbal összehasonlíthatja a korábbi adásidőt a friss műsorújságban szereplővel. A listában a műsor címe és a csatorna mellett a régi és az új kezdési, illetve befejezési időpont is szerepel. Bizonytalan egyezésre a program külön figyelmeztet. Ilyenkor ellenőrizze, hogy ugyanarról az adásról van-e szó. Válassza ki a kívánt időpontváltozást, majd erősítse meg a módosítást.

A program alapértelmezés szerint az eredetileg megadott számú perccel az új kezdési időpont előtt értesíti. Ha korábban elhalasztotta a jelzést, választhat, hogy annak időpontja is annyival tolódjon el, amennyivel a műsor kezdete, vagy visszaálljon az eredeti értesítési beállítás. A **Jelzés a műsorújság frissítése után, ha megváltozott egy értesítésre kijelölt műsor adásideje** jelölőnégyzettel külön figyelmeztetést is kérhet. Az értesítés időpontja ekkor is csak jóváhagyás után módosul.

## Műsorarchívum {#catch-up}

Az archívumot biztosító csatornákon a korábban sugárzott műsorok utólag is megtekinthetők. Az ilyen csatornák helyi menüjéből megnyitható Műsorarchívum ablak dátummal és időponttal együtt sorolja fel a korábbi műsorokat.

- A Fel és Le nyílbillentyűvel mozoghat a műsorok között.
- Az Enter lejátssza a kijelölt műsort.
- Az Alkalmazásgomb vagy a Shift+F10 megnyitja a helyi menüt. A Megnyitás paranccsal lejátszhatja a kijelölt műsort, a Letöltés lehetőséggel pedig fájlba mentheti.
- A Tab a műsorlista és a kijelölt elem leírása között vált.
- Az Escape bezárja az ablakot.

Ha egy archív műsor megtekintése után bezárja a beépített lejátszót, a program visszatér a műsorarchívum listájához, és a kijelölés az imént megtekintett műsoron marad.

Az archívum időbeli terjedelme szolgáltatónként eltér; rendszerint az elmúlt néhány nap műsorai érhetők el.

### Archív műsorok letöltése {#catch-up-downloads}

A Letöltés parancs az archív műsort a letöltési mappába menti; ennek beállításáról a Felvételek című részben olvashat. A fájlnév a csatorna nevét és a műsor eredeti sugárzási időpontját tartalmazza. Minden letöltéshez külön ablak tartozik, amely egyetlen, csak olvasható mezőben jelzi az előrehaladást, az eltelt és a becsült hátralévő időt, valamint az addig letöltött adatmennyiséget.

- Az Escape megnyomása vagy az ablak bezárása csak elrejti a letöltési ablakot; maga a folyamat tovább fut.
- A Nézet > Letöltések megjelenítése (Ctrl+Shift+D) paranccsal ismét előhívhatja a letöltési ablakokat.
- A Mégse gomb megerősítés után megszakítja a letöltést. A megszakított letöltés később nem folytatható.

Ha a letöltés nem sikerül, az ablak jelzi a hiba okát. Átmeneti probléma esetén a program néhányszor automatikusan újrapróbálkozik. Sok szolgáltató fiókonként egyszerre csak egy adatfolyamot engedélyez. Ha a szolgáltató megtagadja a letöltést, állítsa le az ugyanehhez a fiókhoz tartozó egyéb lejátszást, majd próbálja meg újra.

## Beépített lejátszó {#built-in-player}

A beépített lejátszó a programon belül játssza le a csatornákat. A lejátszó ablaka egy csatorna elindításakor nyílik meg, kivéve, ha a Beállítások > Lejátszó megjelenítése az Enter lenyomására lehetőség ki van kapcsolva. Utóbbi esetben a lejátszás elindul, de az ablak nem jelenik meg.

A beépített lejátszó a VLC-n keresztül játszik le, ezért a VLC-nek telepítve kell lennie a számítógépén; a program maga nem tartalmazza a VLC-t. Ha a VLC hiányzik, egy csatorna lejátszása ezt jelzi ahelyett, hogy csendben meghiúsulna: telepítse a VLC 3.0-s vagy újabb verzióját, majd próbálja újra.

A lejátszó kezelőelemei Tab-sorrendben: Szünet vagy Lejátszás, Leállítás, Rögzítés, Átküldés, Teljes képernyő, Hangerőszabályzó és Hangsáv kiválasztása.

A lejátszó fontosabb billentyűparancsai:

- Szóköz: aktiválja a fókuszban lévő gombot; ha például a Szünet gombon áll, szünetelteti a lejátszást, újbóli megnyomásakor pedig folytatja.
- Ctrl+P: lejátszás vagy szünet.
- Ctrl+S: lejátszás leállítása.
- Ctrl+R: az éppen nézett adás rögzítésének elindítása, illetve leállítása.
- Fel és Le nyílbillentyű: a hangerő módosítása 2 százalékpontos lépésekben. Ctrl+Fel és Ctrl+Le: 5 százalékpontos lépésekben változtatja a hangerőt.
- A: a következő hangsáv kiválasztása.
- S: váltás a feliratsávok között. A sorban a Kikapcsolva lehetőség is szerepel. Sávot a Lejátszás > Feliratok menüben választhat; külső állomány megnyitására a Feliratfájl betöltése parancs szolgál.
- Shift+S: a feliratok automatikus felolvasásának be- vagy kikapcsolása.
- C: az aktuális felirat felolvasása; ha éppen nem látható szöveg, a legutóbb megjelenített bejegyzés ismételt meghallgatása.
- Page Up és Page Down: lépkedés a már megjelent feliratok között visszafelé, illetve előre a legutóbbi bejegyzésig.
- I: az aktuális csatorna nevének, a jelenlegi és a következő műsor címének, kezdési és befejezési idejének, valamint a rögzítés állapotának bemondása.
- D: a hangkimeneti eszköz kiválasztása.
- Ctrl+C: az adás átküldése másik eszközre.
- F11: a teljes képernyős nézet be- vagy kikapcsolása. A teljes képernyős nézetből az Escape billentyűvel léphet ki.
- Ctrl+W: elrejti a lejátszóablakot; a lejátszás folytatódik.
- Ctrl+Q: bezárja a lejátszóablakot, és leállítja az adást.
- Igény szerinti tartalom vagy helyi felvétel lejátszásakor a Ctrl+Bal és a Ctrl+Jobb 10 másodperccel, a Ctrl+Shift+Bal és a Ctrl+Shift+Jobb 60 másodperccel ugrik vissza, illetve előre. A Ctrl+T pontos időpont megadására szolgál, a T pedig bemondja az eltelt időt, a teljes időtartamot és a hátralévő időt.

Ugyanezek a parancsok a lejátszó Lejátszás menüjéből is elérhetők. Ha egy élő adás megszakad, a lejátszó automatikusan megkísérli az újracsatlakozást, és megtartja a korábban kiválasztott hangsávot.

A Lejátszás > Elalvásidőzítő… paranccsal beállíthatja, hogy a beépített lejátszás 1–1440 perc múlva leálljon. Az időzítést 0 megadásával kapcsolhatja ki. A következő ablakban a leállítást megelőző fokozatos halkítás időtartamát adhatja meg másodpercben. Alapértéke 5; 0 esetén a hangerő változatlan marad. Legfeljebb 300 másodperces halkítás állítható be, amely nem lehet hosszabb a teljes visszaszámlálásnál. A Mégse bármelyik ablakban megőrzi a korábbi időzítést.

A fokozatos halkítás kizárólag a beépített lejátszó műsorhangját érinti; a képernyőolvasó, a feliratfelolvasás és a külső lejátszók hangereje, valamint a felvételek tartalma nem változik. Ha közben módosítja a hangerőt, a program az új értéket veszi alapul. Az időzítés törlésekor és a következő lejátszás indításakor a felhasználó által választott szint áll vissza. A visszaszámlálás csatornaváltás, újracsatlakozás és a helyben tárolt adáson belüli ugrás után is folytatódik; a kézi leállítás vagy a lejátszóablak bezárása megszünteti. Lejáratakor a felvételek folytatódnak, és a számítógép bekapcsolva marad. A halkítás beállított időtartamát a program megjegyzi, az aktív visszaszámlálás azonban újraindítás után nem folytatódik.

A Lejátszás > Élő adás helyi tárolása… paranccsal ideiglenesen megőrizheti az élő műsor már beérkezett részét. A funkció kezdetben ki van kapcsolva. Engedélyezésekor 1–30 perces megőrzési idő és 64–4096 MiB közötti, adatforrásonként érvényes tárhelykorlát állítható be; az alapérték 10 perc és 512 MiB. Az időtartamnál megadott 0 kikapcsolja a helyi tárolást. Bármelyik határ elérésekor a legrégebbi részletek törlődnek. Ha folyamatban lévő felvételek miatt több adatforrás marad aktív, azok tárhelyigénye összeadódik; ehhez a fájlrendszer járulékos helyfoglalása is hozzájárul. A megőrzött előzmény az alkalmazás bezárása után nem érhető el.

A Lejátszás > Élő adás visszatekerése… paranccsal másodpercben adhatja meg, mennyivel korábbi részhez kíván visszatérni. A tényleges ugrási pontot az adás kulcsképei határozzák meg, ezért az eltérhet a kért időponttól. A Visszatérés az élő adáshoz lehetőség a legutóbb teljesen beérkezett részletre lép; ez néhány másodperccel követheti a szolgáltató élő adását. A visszatekerés nem változtatja meg a lejátszási sebességet, és nem nyit új szolgáltatói kapcsolatot. Hosszabb szüneteltetéskor a korábbi pozíció kikerülhet a megőrzött időszakból; ekkor a műsor a még elérhető legrégebbi részlettől folytatódik, amiről állapotüzenet tájékoztat.

A helyi tárolás a beépített lejátszó élő adásaihoz használható; külső lejátszókra és távoli eszközökre nem terjed ki. Hálózati kimaradás vagy lassú háttértár mellett továbbra is előfordulhat várakozás. Egyes források, például különálló hang- vagy feliratsávot használó HLS-adások nem alakíthatók át a szükséges helyi formátumra a sávok megőrzésével. Ha az indítás meghiúsul, kapcsolja ki a tárolást, majd kísérelje meg a közvetlen lejátszást.

Ebben az üzemmódban külső feliratfájl nem tölthető be, mert időzítése nem rendelhető megbízhatóan az élő adáshoz. A támogatott, adásba ágyazott feliratok a műsorral együtt haladnak. Visszatekeréskor a korábbi feliratfelolvasási munkamenet megszűnik, így az előző pozícióhoz tartozó szöveg nem kerül át az új időponthoz. A helyi tárolás önmagában nem teszi lehetővé az egyébként nem támogatott élő feliratok felismerését vagy felolvasását.

A Némítás be- és kikapcsolása paranccsal elnémíthatja a beépített lejátszót, illetve visszakapcsolhatja a hangját. A művelet sem a lejátszást, sem a rögzítést nem szakítja meg. Alapértelmezett gyorsbillentyűje a főablakban Ctrl+Shift+M, a lejátszóban M; mindkettő módosítható a Billentyűparancsok beállításainál. A némítás csatornaváltáskor és újracsatlakozáskor is megmarad. A Lejátszó > Hangerő megjegyzése csatornánként lehetőség kezdetben ki van kapcsolva. Bekapcsolásakor a program lejátszási listánként, illetve szolgáltatónként külön megjegyzi az egyes csatornákhoz választott hangerőt. Amelyik csatornához még nem tartozik mentett érték, az a lejátszó általános hangerejével szólal meg. Egyik funkció sem változtatja meg a képernyőolvasó hangerejét.

A beépített lejátszó Lejátszás menüjében a Könyvjelző hozzáadása… paranccsal elmentheti egy igény szerinti videó vagy helyi felvétel aktuális lejátszási pozícióját. Ehhez olyan ismert időtartamú tartalom szükséges, amelyben időpontra lehet ugrani. A Könyvjelzők… ablak az adott tartalomhoz mentett bejegyzéseket sorolja fel: az Enter vagy az Ugrás a könyvjelzőhöz a kijelölt pozícióra lép; az Átnevezés… és a Törlés a kiválasztott bejegyzést módosítja, illetve távolítja el. Egy tartalmon belül minden könyvjelzőnek különböző nevet kell adni. Összesen legfeljebb 1000 könyvjelző menthető. Ezek az automatikusan megjegyzett folytatási pozíciótól függetlenül használhatók.

Ha bekapcsolta az „Élő adás helyi tárolása…” funkciót, a beépített lejátszó „Lejátszás” menüjében válassza „Az elmúlt percek mentése…” parancsot. Az ablak jelzi, hány másodpercnyi adás áll rendelkezésre. Adja meg a kívánt időtartamot, majd válasszon új fájlnevet. A program a már lezárult adásszakaszokat teljes hosszukban menti. Az elkészült MPEG-TS-fájl ezért a kértnél valamivel hosszabb részletet tartalmazhat. A „Mégse” gombbal megszakíthatja a mentést. A lejátszás és a külön elindított felvétel eközben is folytatódik.

### Hangsávok {#audio-tracks}

Egy csatorna több hangsávot is tartalmazhat, például különböző nyelvű hangot vagy audionarrációt. Az A billentyű a következő hangsávra vált; ugyanezt a Lejátszás > Hangsáv menüből is megteheti. A Tab billentyűvel elérhető Hangsáv kiválasztása mező mindig az aktuálisan hallható sáv nevét jelzi.

A program megjegyzi az adott csatornához kézzel kiválasztott hangsávot, és a következő lejátszáskor ismét azt választja ki. Az automatikus választási lehetőségekről az Előnyben részesített hangsáv című részben olvashat.

### Feliratfelolvasás {#subtitle-speech}

Helyi MKV- vagy MKA-felvétel lejátszásakor a **Lejátszás** menüben válassza a **Beágyazott feliratsáv felolvasása…** parancsot. A sáv kiválasztásában a nyelvkód és a cím is segíthet, ha a fájl tartalmazza ezeket az adatokat. A képként tárolt feliratok mellett a **Nem olvasható fel** jelzés áll. Ha a **Feliratok felolvasása** be van kapcsolva, a szöveg a felvétellel szinkronban hangzik el. Az aktuális és az előző felirat külön is meghallgatható. Másik feliratforrás kiválasztásakor vagy a lejátszás leállításakor véget ér az addig használt sáv felolvasása.

Külső SRT-, ASS-, SSA- vagy WebVTT-fájlt a **Lejátszás** menü **Feliratfájl betöltése…** parancsával nyithat meg. A Shift+S billentyűparancs be- vagy kikapcsolja az automatikus felolvasást. Bekapcsolt állapotban a szöveg a lejátszóablak elrejtése után is a megadott időzítéssel hangzik el. Az aktuális felirat a kezelőelemek után külön szövegmezőben is elérhető. ASS- és SSA-fájloknál a program a párbeszédeket olvassa fel. A formázási utasításokat és a vektoros rajzokat kihagyja. Az élő adások beágyazott feliratait a beépített lejátszó csak a képernyőn tudja megjeleníteni.

A Beállítások > Feliratfelolvasás almenüben kiválaszthatja, hogy a képernyőolvasó vagy az alkalmazás saját beszédhangja szólaltassa meg a szöveget. Utóbbi kizárólag Windows rendszeren, SAPI-támogatással használható. A felolvasási sebességet a Beállítások > Feliratfelolvasás > Az alkalmazás felolvasási sebessége… paranccsal módosíthatja. A -10 és +10 közötti skálán a 0 az alapérték. A beállítás nem változtatja meg a műsor lejátszási sebességét, és a képernyőolvasó beszédére sincs hatással.

Az alkalmazás felolvasási hangerejét és kimeneti eszközét ugyanitt, a médialejátszó beállításaitól függetlenül módosíthatja. A kipróbáláshoz a program próbamondatot játszik le. A választást ezt követően megerősítheti; elutasítás esetén az előző beállítás marad érvényben. Vezetékes vagy Bluetooth-fejhallgatót, illetve külön hangkártyát akkor választhat, ha azt a rendszer az alkalmazás beszédhangjához elérhető kimenetként felsorolja.

Az eszköz elérhetetlenné válásakor a felolvasás alapértelmezés szerint a kapcsolat helyreállásáig szünetel. Külön engedélyezheti a rendszer alapértelmezett kimenetére történő átváltást. Ezek a beállítások az alkalmazás beszédhangjára vonatkoznak; a képernyőolvasó hangerejét és kimenetét annak saját beállításaiban módosíthatja.

A Lejátszás > Aktuális felirat felolvasása (C) paranccsal az éppen látható szöveget hallgathatja meg; ennek hiányában a legutóbbi bejegyzés hangzik el. Az Előző felirat (Page Up) és a Következő felirat (Page Down) segítségével visszatérhet a korábbi bejegyzésekhez, így ismét meghallgathatja az elmulasztott mondatokat. Ezekkel a léptetőparancsokkal a lejátszás aktuális időpontját követő feliratok nem érhetők el. A parancsok az automatikus felolvasás kikapcsolt állapotában is használhatók.

A főablak Beállítások > Feliratfelolvasás almenüjéből szintén elérhető az aktuális és az előző bejegyzés meghallgatása, valamint a Legutóbb megjelent feliratok áttekintése… ablak.

Az MPV szöveges feliratai az alkalmazás által indított és felügyelt munkamenetben olvashatók fel; az önállóan elindított példányokra ez nem vonatkozik. A képként tárolt feliratok szövegfelismerése nem támogatott. Más külső lejátszóknál a feliratok képi megjelenítése önmagában nem biztosít felolvasási lehetőséget.

A Beállítások > Feliratfelolvasás > Feliratfelolvasás támogatása… ablakban ellenőrizheti, hogy az egyes lejátszók támogatják-e a szöveges feliratok felolvasását. Az „elérhető”, „ez a lejátszó nem támogatja” és „még nincs ellenőrizve” állapotok eltérő jelentésűek; az utóbbi nem tekinthető a működés igazolásának.

A Lejátszás > Felirat időzítése… (Ctrl+Shift+T) ablakban a felirat időzítését ezredmásodpercben, legfeljebb tíz perccel módosíthatja mindkét irányban. A léptetőmező 500 ezredmásodperces lépésekben változtatja az értéket; pozitív értéknél a felirat később jelenik meg, és a beépített lejátszó a fájlból betöltött feliratot is később olvassa fel. Az Időzítés alaphelyzetbe állítása gomb nullát állít be; a Mégse megőrzi a korábbi értéket. Új tartalom indításakor az igazítás alaphelyzetbe kerül. Az időzítés módosítása nem érinti a műsor lejátszási sebességét vagy a képernyőolvasó beszédét.

Ha a megnyitott helyi felvételben előre és hátra is ugorhat, a betöltött felirat teljes szövegében kereshet. A **Lejátszás** menü **Feliratfájl betöltése…** parancsával nyisson meg egy külső fájlt. Ha a felvétel tartalmaz szöveges feliratsávot, azt a **Beágyazott feliratsáv felolvasása…** paranccsal választhatja ki. Ugyanebben a menüben válassza a **Keresés a felvétel feliratában…** parancsot, és írja be a keresett szót vagy kifejezést. A találati listában az eredeti időpont és a hozzá tartozó szöveg szerepel. Az Enter billentyűvel vagy az **Ugrás időpontra…** gombbal a kijelölt feliratrész elejére ugorhat, ha pontosan egy találatot jelölt ki. Ha módosította a felirat időzítését, a lejátszó az ugrásnál ezt is figyelembe veszi.

Helyi felvétel lejátszásakor a **Lejátszás** menü **Felirat mentése szövegfájlba…** parancsával TXT-formátumban mentheti a betöltött felirat teljes szövegét. A fájlban minden feliratrészlet előtt annak eredeti kezdési és befejezési időpontja szerepel, ezredmásodperces pontossággal. A felirat időzítésének módosítása a mentett időpontokat nem érinti. Ha csak a keresés egyes találataira van szüksége, jelölje ki őket, majd válassza a **Kijelölt találatok mentése…** gombot.

### Hangkimeneti eszköz {#audio-output-device}

A Lejátszás > Hangkimeneti eszköz (D) paranccsal kiválaszthatja, melyik hangszórón vagy fejhallgatón szóljon a beépített lejátszó hangja. Így például a műsor és a képernyőolvasó hangját eltérő kimenetre irányíthatja. Az „A rendszer alapértelmezett eszköze” beállítás a Windowsban kijelölt kimenetet követi. A program megjegyzi a választását.

### Hangszínszabályzó {#equalizer}

A lejátszó ablakában a Lejátszás > Hangszínszabályzó paranccsal alakíthatja a beépített lejátszó hangzását. A Tab billentyűvel lépkedhet a vezérlők között: a Hangszínszabályzó engedélyezése kapcsoló, az Előbeállítás választó (Sík, Mélyhangkiemelés, Magashangkiemelés, Beszédérthetőség, Klasszikus, Rock, Pop, Dance, Lágy és Fejhallgató), az Előerősítés csúszka és tíz sávcsúszka 60 Hz-től 16 kHz-ig. A nyílbillentyűk egy decibellel állítják a fókuszban lévő csúszkát, -20 és +20 között, és minden csúszka bemondja a sávját és az értékét. A módosítások azonnal hallhatók; előbeállítás választásakor a hangszínszabályzó bekapcsol, csúszka mozgatásakor az előbeállítás Egyéni lesz. A Visszaállítás minden csúszkát nullára állít. Az OK menti a beállításokat; a Mégse, illetve az Escape visszaállítja a párbeszédablak megnyitásakor érvényes beállításokat. A beállításokat a program megőrzi, és a beépített lejátszó minden csatornájára érvényesek. A külső lejátszók a saját hangbeállításaikat használják, így a hangszínszabályzó nem módosítja a hangjukat.

### A lejátszó vezérlése a főablakból {#player-from-main-window}

A főablak Lejátszó menüjéből anélkül vezérelheti a beépített lejátszót, hogy annak ablakára kellene váltania:

- Beépített lejátszó megjelenítése: Ctrl+Shift+J.
- Lejátszás/szünet: Ctrl+Shift+P.
- Leállítás: Ctrl+Shift+S.
- Átküldés / kapcsolódás: Ctrl+Shift+C.
- Ctrl+Fel és Ctrl+Le: a hangerő módosítása.

## Médialejátszó {#media-player}

A Beállítások > Használandó médialejátszó menüpont határozza meg, melyik program játssza le a csatornákat. Választhatja a Beépített lejátszót vagy egy külső programot, például VLC-t, MPC-t, MPC-BE-t, MPV-t, PotPlayert, Kodit vagy SMPlayert. Az Egyéni lejátszó… lehetőséggel más program futtatható fájlját is megadhatja.

A rögzítés, az archív műsorok letöltése és az átküldés a kiválasztott médialejátszótól függetlenül ugyanúgy használható. Az ebben az útmutatóban ismertetett hangsávkezelési funkciók és lejátszóbillentyűk azonban kifejezetten a beépített lejátszóra vonatkoznak.

## Előnyben részesített hangsáv {#preferred-audio-track}

A Beállítások > Előnyben részesített hangsáv menüpontban szabályozhatja, hogy a beépített lejátszó automatikusan melyik hangsávot használja.

- Az „Audionarrációs hangsáv előnyben részesítése, ha elérhető” beállítás minden olyan csatornán ezt a sávot választja, ahol a program felismeri. Több nyelven használatos megnevezést is azonosít – például audio description, AD, Audiodeskription és Hörfilm –, és a műsorszolgáltató által az audionarrációhoz rendelt jelölést is figyelembe veszi.
- A szövegmezőben fontossági sorrendben, vesszővel elválasztva adhatja meg a kívánt hangsávok nevét vagy nyelvét, például: audio description, English. A szolgáltató által használt megnevezéseket adja meg. Ha a mezőt üresen hagyja, a program megtartja azt a hangsávot, amellyel a csatorna alapértelmezés szerint elindul.

Ha a lejátszóban kézzel választ hangsávot, a program ezt megjegyzi az adott csatornához, és a következő lejátszáskor az automatikus szabályok helyett ezt használja. Azoknál a csatornáknál, amelyekhez még nem tartozik egyedi választás, a legutóbb kézzel kiválasztott hangsávot veszi alapul.

A rögzítési formátumtól függ, hány hangsáv kerül a felvételbe. MKA esetén valamennyi megmarad eredeti kódolással. A többi hangrögzítési formátumnál a program csak egy sávot ment, a hangsávválasztási beállításokat figyelembe véve. Videofelvételnél minden hangsáv bekerül a fájlba; ha a választott sáv azonosítható, alapértelmezettként jelöli meg a program.

## Felvételek {#recordings}

Ha a helyi felvételben előre és hátra is ugorhat, nyissa meg a beépített lejátszó **Lejátszás** menüjét, és válassza a **Felvétel lejátszási sebessége…** parancsot. A normál sebesség mellett lassított (0,75×) és gyorsított (1,25×, 1,5× vagy 2×) lejátszás is választható. Az eredeti sebesség visszaállításához használja a **Normál sebesség** parancsot.

A **Felvételtárban** jelöljön ki egy vagy több felvételt, majd nyomja meg a **Hozzáadás a lejátszási sorhoz** gombot. A **Felvételek lejátszási sora…** gombbal megnyithatja a listát. Minden címnél megtudhatja, hányadik helyen áll, és összesen hány felvétel vár lejátszásra. A Ctrl nyomva tartása mellett a felfelé mutató nyíllal előrébb, a lefelé mutatóval hátrébb helyezheti a kijelölt elemet. A Delete billentyűvel kiveheti a sorból.

Az első felvétel elindításához nyomja meg az **„A sor lejátszása”** feliratú gombot. A program minden felvételt az elejétől játszik le. Amikor az egyik véget ér, a következő automatikusan elindul. A lejátszó **Leállítás** parancsával azonnal megállíthatja az egész sort. Ha a megkezdett műsort még szeretné végighallgatni vagy végignézni, a sor ablakában válassza a **Leállítás az aktuális felvétel végén** gombot. Ha a következő fájl hiányzik, megváltozott vagy még készül, a lejátszás ennél az elemnél megáll.

**A felvétel fejezetei…** parancs a beépített lejátszó **Lejátszás** menüjében található. Ha a fájl tartalmaz fejezeteket, a lista a címüket és a kezdési idejüket is megadja. Cím nélküli fejezetnél a sorszám jelenik meg. Jelölje ki a kívánt részt, majd az Enter billentyűvel ugorjon az elejére.

A program bármely csatorna adását képes fájlba rögzíteni akkor is, ha közben másik csatornát néz, vagy éppen semmilyen lejátszás nincs folyamatban.

- A Felvételek > Rögzítés indítása (Ctrl+Shift+R) a főablakban kijelölt csatorna rögzítését kezdi meg. A parancs ismételt használata leállítja a folyamatot.
- A csatorna helyi menüjében található Rögzítés parancs ugyanezt teszi. A beépített lejátszó Rögzítés parancsa (Ctrl+R) az éppen nézett adást rögzíti.
- A Felvételek > Rögzítés leállítása paranccsal befejezheti a kijelölt csatornán folyó felvételt. Az Összes rögzítés leállítása valamennyi aktív felvételt befejezi.
- A Felvételek > Felvételek mappájának megnyitása paranccsal megnyithatja a mentett fájlokat tartalmazó mappát.
- A Felvételek > Letöltési mappa beállítása… paranccsal választhatja ki ezt a mappát. Az archív műsorok letöltött fájljai is ide kerülnek.
- Minden rögzítéshez külön naplófájl készül a felvételek mappáján belül található logs könyvtárban. Ha a rögzítés figyelmeztetéssel vagy hibával fejeződik be, az értesítés összesíti a naplóban talált figyelmeztetéseket, hibákat és végzetes hibákat. A részletek a naplófájlban olvashatók. A fájl végén összefoglaló található a tervezett és a tényleges időtartamról, valamint az összes figyelmeztetésről és hibáról, típus és előfordulási időpont szerint csoportosítva.

Ha a beépített lejátszóban éppen nézett csatornát kezdi rögzíteni, a lejátszás és a rögzítés ugyanazt a szolgáltatói kapcsolatot használja. Emiatt a funkció olyan fiókokkal is működik, amelyek egyszerre csak egy adatfolyamot engedélyeznek.

A rögzítés leállításakor a program megkísérli a fájl szabályos lezárását. Ez a formátumtól és a fájl méretétől függően hosszabb ideig is eltarthat.

Ha az élő adás helyi tárolásának bekapcsolása után indítja el ugyanannak a forrásnak a rögzítését, a felvétel és a lejátszás közös bejövő adatfolyamot használhat. A mentés a legfrissebb elkészült részlettől kezdődik, nem a visszatekert lejátszási pozíciót követi. A lejátszó leállítása nem szünteti meg a felvételhez szükséges forrást. Amíg az utóbbi a helyi tárolóra támaszkodik, annak kikapcsolását a program megakadályozza. Egyetlen adatfolyamot engedélyező előfizetésnél másik csatorna megnyitását a folyamatban lévő rögzítés továbbra is korlátozhatja.

A Felvételek > Felvételi mappa ellenőrzése… paranccsal megvizsgálhatja a tényleges mentési hely elérhetőségét, írhatóságát és szabad kapacitását. Az ellenőrzés rövid írási próbát végez egy saját ideiglenes fájllal, amelyet utána eltávolít; a meglévő felvételeket nem módosítja és nem törli. A kézzel kért vizsgálat a háttérben fut. A megjelenő eredmény a ténylegesen ellenőrzött mappát, a szabad helyet és az indításhoz előírt alsó határt tartalmazza.

A Felvételek > Minimális szabad hely… menüpontban 0–65536 MiB közötti értéket adhat meg; alapértelmezése 256 MiB. Ha a felvétel indításakor ennél kevesebb hely áll rendelkezésre, a rögzítés nem indul el. A 0 csak ezt a mérethatárt kapcsolja ki: a mappának továbbra is írhatónak kell lennie, és a szabad kapacitást is meg kell tudni állapítani. Az előírt értékkel pontosan megegyező mennyiség elegendő az indításhoz.

Az ellenőrzés a kézzel indított és az ütemezett felvételek, valamint a rögzítőmotort használó archív műsorletöltések indításakor is megtörténik. Nem az ütemezés felvételekor mért, esetleg már elavult adatokra támaszkodik. Hiba esetén az ütemezett felvétel sikertelen állapotba kerül; a hely felszabadítása után szükség lehet az ismételt ütemezésre. Más programok és a folyamatban lévő felvételek később is fogyaszthatják a tárhelyet. A vizsgálat ezért nem garantálja a teljes műsor rögzíthetőségét, nem foglal le előre lemezterületet, és a felvétel közben nem tart fenn állandó szabadhely-tartalékot. Elegendő kapacitásról továbbra is a felhasználónak kell gondoskodnia.

A Felvételek > Szabad tárhely figyelése szolgáltatás rögzítés közben a háttérben, rendszerint öt másodpercenként ellenőrzi az érintett meghajtókon rendelkezésre álló szabad helyet. A meghajtók vizsgálata egymástól függetlenül történik. A figyelmeztetés alapértelmezés szerint be van kapcsolva, és 1024 MiB alatt jelenik meg. Az automatikus leállítás kezdetben ki van kapcsolva; bekapcsolásakor megadhatja azt a határértéket – alapértelmezés szerint 256 MiB-ot –, amely alatt a program megkezdi a felvételfájlok szabályos lezárását. A figyelmeztetési határérték nem lehet kisebb a leállításinál. Az ugyanarra a meghajtóra készülő felvételekről közös figyelmeztetés érkezik; az automatikus leállítás az összes érintett felvételre vonatkozik. Az ellenőrzés nem foglal le tárhelyet, és teljesen betelt vagy leválasztott meghajtón nem garantálja a fájlok sikeres lezárását.

A Felvételek > Felvételtár legfeljebb 20 mappa lezárt felvételeit jeleníti meg; ezek közé a mindenkori felvételi mappa is beletartozik. A Mappa hozzáadása… paranccsal egy meglévő mappát vehet fel a listába, az új felvételek mentési helyét azonban ez nem módosítja. A Mappa eltávolítása a felvételtárból parancs a fájlokat érintetlenül hagyja. A mindenkori felvételi mappa nem távolítható el a listából.

Cím, csatorna vagy dátum alapján kereshet. A Lejátszás / Folytatás megnyitja a kijelölt fájlt, és – ha van mentett lejátszási pozíció – felajánlja a folytatást. Az időtartam és a felvétel állapota akkor jelenik meg, ha rendelkezésre áll; régebbi fájloknál az Ismeretlen jelzés szerepelhet. A folyamatban lévő felvételek és a beépített lejátszóban éppen megnyitott fájlok nem kerülnek a listába. A Cím átnevezése… csak a megjelenített címet módosítja: a fájlnév, a folytatási pozíció és a könyvjelzők megmaradnak. A Frissítés újra beolvassa a mappa tartalmát.

A rögzítés közben észlelt hibák és figyelmeztetések helyét a felvételben is megkeresheti. Jelölje ki a fájlt a Felvételtárban, majd nyomja meg a Felvételi problémák időpontjai gombot. A listában a fájl saját naplójából azok a bejegyzések jelennek meg, amelyekhez időpont tartozik. Válasszon ki egyet, és nyomja meg az Entert. A beépített lejátszó a kijelölt időponttól játssza le a felvételt. A „becsült időpont” jelölés azt jelenti, hogy a napló a rögzítés kezdete óta eltelt időt adja meg. Megszakítás után ezért előfordulhat, hogy a keresett rész a fájlban valamivel korábban hallható vagy látható.

Az Áthelyezés a felvételi lomtárba… parancs a fájlt az alkalmazás saját, az adott felvételi mappán belül tárolt lomtárába helyezi; ettől még nem szabadul fel tárhely. Ezeket a fájlokat a Törölt felvételek megjelenítése jelölőnégyzettel teheti láthatóvá. A Felvétel visszaállítása az eredeti mappába helyezi vissza a fájlt, és nem ír felül azonos nevű meglévő állományt. Ebben a nézetben a Felvételfájl törlése megerősítés után végleg törli a kijelölt fájlt. Az Ütemezett felvételek listájából eltávolított bejegyzéshez tartozó médiafájl megmarad.

Az Összes felvételi mappa lehetőség a beállított mappák közös nézetét nyitja meg. Állapot szerint szűrhet, illetve dátum, cím, időtartam vagy fájlméret alapján rendezhet; a Csökkenő sorrend jelölőnégyzet megfordítja a rendezés irányát. A Ctrl+A valamennyi megjelenített sort kijelöli. Az állapotsor a kijelölt felvételek számát és összesített méretét is közli. A lomtárba helyezés, a végleges törlés és a visszaállítás több kijelölt fájlon is végrehajtható; lejátszáshoz és címváltoztatáshoz egyetlen felvételt jelöljön ki. A beolvasás és a szűrés a háttérben fut. Az ablak bezárása a már jóváhagyott fájlműveletet nem szakítja meg.

A Felvételtár ablak Lista exportálása CSV-fájlba… gombja az éppen látható, szűrt és rendezett listát menti. Az oszlopok a címet, a csatornát, a dátumot, az időtartamot, az állapotot és a fájlméretet tartalmazzák; elérési út és adatfolyamcím nem kerül a fájlba. A képletként értelmezhető előtaggal kezdődő szöveges mezőket a program szövegként jelöli meg. Bezáráskor a felvételtár megjegyzi a mappát, a keresőkifejezést, az állapotszűrőt, a rendezés alapját és irányát. Újbóli megnyitáskor a törölt felvételek megjelenítése mindig ki van kapcsolva. Az exportálás csak kérésre fut, és nem olvassa be újra a médiafájlokat.

Ha rögzítés közben kezdeményezi a kilépést, a program felsorolja a folyamatban lévő felvételeket, és megerősítést kér. Az alapértelmezett válasz a **Nem**. Ezt választva a rögzítés folytatódik. Ha jóváhagyja a kilépést, az alkalmazás leállítja a rögzítéseket, és megvárja a fájlok lezárására indított műveletek befejezését.

A **Felvételek lejátszási sora** ablakban a **Lejátszási sor mentése…** gombbal névvel láthatja el és a beállított sorrendben mentheti a várakozó felvételek listáját. Legfeljebb 30 mentett lejátszási sor tárolható, soronként legfeljebb 500 felvétellel. Menteni, betölteni és törölni akkor lehet, amikor a sor lejátszása nincs folyamatban. A **Mentett lejátszási sor betöltése…** gombbal visszaállíthatja a korábbi összeállítást. Ha a jelenlegi sor nem üres, a program megerősítést kér annak lecserélése előtt. Az egyes fájlokat közvetlenül lejátszásuk előtt ellenőrzi. A **Mentett lejátszási sor törlése…** gomb kizárólag a mentett listát törli, a felvételfájlokat nem.

A **Felvételek > Felvételi értesítések…** ablakban megadhatja, hogyan tájékoztassa a program a felvétel sikeres megkezdéséről és befejezéséről. Alapértelmezés szerint a **Párbeszédablak megjelenítése** lehetőség van kiválasztva. A **Bemondás és mentés az értesítési előzményekbe** beállításnál rövid bemondás hangzik el, a részletes üzenet pedig bekerül az előzményekbe. A **Csak mentés az értesítési előzményekbe** lehetőség választásakor a program nem jelenít meg párbeszédablakot, és nem is mondja be ezeket az értesítéseket. A bejegyzéseket a **Nézet > Értesítési előzmények…** ablakban olvashatja el. A beállítás a hibákról és figyelmeztetésekről szóló üzenetek megjelenítését nem érinti.

Ha egy helyi felvételből külön fájlba szeretne menteni egy részletet, előbb jelöljön meg legalább egy pontot a felvétel eleje és vége között a **Könyvjelző hozzáadása…** paranccsal. Ezután válassza a **Lejátszás > Felvételrészlet mentése…** parancsot. A meglévő könyvjelzők, valamint a felvétel kezdete és vége közül választhatja ki a részlet kezdő- és végpontját. A program a háttérben új MKV-fájlt készít: az első videósávot, ha van ilyen, H.264-kódolással, az összes hangsávot pedig AAC-kódolással menti. Az újrakódolás veszteséges. A feliratok és a fejezetek nem kerülnek bele az új fájlba. Az eredeti felvétel változatlan marad, és a program nem ír felül meglévő célfájlt. Ha a mentés közben leállítja a lejátszást, másik felvételre vált vagy bezárja a lejátszót, a művelet megszakad.

### Rögzítési formátumok {#recording-formats}

A Felvételek > Rögzítési formátum menüponttal választhatja ki, milyen formátumban mentse a program a felvételeket:

- Eredeti minőség (újrakódolás nélkül, MKV): a szolgáltató által küldött kép- és hangadatokat érintetlenül menti, valamennyi hangsávval és feliratsávval együtt.
- **MP4 – eredeti videó, AAC-hang**: a program a videósávokat újrakódolás nélkül menti, a hangsávokat pedig AAC-formátumba alakítja, sávonként 192 kbit/s célbitsebességgel. A feliratok és a teletext kimaradnak.
- Újrakódolás x264 használatával (MKV vagy MP4): kisebb méretű, újrakódolt fájlt készít, de a művelet lényegesen nagyobb processzorterheléssel jár.
- Csak hang (MP3 V0, FLAC, WAV, AAC M4A vagy Opus): kizárólag a hangot menti; különösen rádióadások rögzítésére alkalmas.

Ha az adás csak hangot tartalmaz, a program hangrögzítési formátumot használ. Az **MKA – minden hangsáv eredeti kódolással** beállítással az összes hangsáv egyetlen Matroska-hangfájlba kerül, újrakódolás nélkül. Ha valamelyik sáv így nem menthető, válasszon másik hangformátumot.

### Ütemezett felvételek {#scheduled-recordings}

Az **Ütemezett felvételek** ablakban az **Időpontváltozások áttekintése…** gombbal ellenőrizheti, változott-e valamelyik felvételre kijelölt műsor adásideje. A program az eredeti csatornán, a korábban meghirdetett kezdés előtti és utáni hat órában keresi az adást. A listában a régi és az új időpont mellett a ráhagyás is szerepel. Bizonytalan egyezésnél ellenőrizze, hogy valóban a keresett műsorról van-e szó. Kiválasztás után az esetleges ütközéseket is áttekintheti. A felvétel időzítése csak akkor módosul, ha elfogadja a változtatást. A kézzel időzített vagy rögzített időpontban ismétlődő felvételek az eredeti ütemezést követik.

Ha automatikus jelzést is szeretne, kapcsolja be az **Értesítés az időpontváltozásokról a műsorújság frissítése után** beállítást. A program a műsoradatok sikeres betöltését követően ellenőrzi az érintett felvételek ütemezését.

Egy későbbi műsor rögzítéséhez válassza a Felvétel ütemezése parancsot a Műsorújság megtekintése vagy a Most adásban ablakban, illetve a megfelelő keresési találat helyi menüjében. Ha ugyanezt közvetlenül egy csatorna helyi menüjéből választja, először annak műsorújsága nyílik meg, hogy kijelölhesse a kívánt műsort. Műsorújság nélkül a Felvételek > Felvétel ütemezése időpont alapján… paranccsal adhatja meg a kezdést és a befejezést.

A Felvételek > Ütemezett felvételek… ablak alapértelmezés szerint valamennyi ütemezett, folyamatban lévő és befejezett felvételt felsorolja az időponttal, a címmel, a csatornával, az állapottal és a formátummal együtt. Az Időpontok módosítása… gombbal egy kijelölt, még el nem indult felvétel kezdését és befejezését, illetve egy folyamatban lévő felvétel befejezési időpontját módosíthatja.

- A kijelölt felvétel helyi menüjét az Alkalmazásgombbal vagy a Shift+F10 billentyűkombinációval nyithatja meg. Itt érhető el a Frissítés, a Mégse és a Törlés. A további parancsok a felvétel állapotától és ismétlési beállításaitól függenek.
- A műsorújságban kijelölt adás helyi menüjében a Rögzítés naponta parancs napi ismétlődést állít be. A Rögzítés hetente lehetőség hétnaponkénti ütemezést hoz létre. Az Azonos című műsorok rögzítése funkció az adott csatorna műsorújságában keresi meg a további alkalmakat, amíg a program fut. A műsorújság sikeres importálása után a program újabb keresést kezdeményez. Ha egy keresés már folyamatban van, az új csak annak befejezése után indul el. A program az epizódszám, ennek hiányában az epizódcím, majd a leírás alapján próbálja felismerni az ugyanahhoz a rögzítési szabályhoz tartozó, már időzített, éppen rögzített vagy sikeresen felvett epizódok ismétléseit. A felismert ismétléseket kihagyja. Ha egyik azonosító adat sem áll rendelkezésre, pusztán az azonos műsorcím miatt nem hagy ki adást. A megszakított ütemezéshez tartozó epizód későbbi ismétlése újból ütemezhető.
- A listában egyszerre több felvétel is kijelölhető; a Ctrl+A az összes sort kiválasztja.
- A Delete vagy a numerikus billentyűzet Delete billentyűje megerősítés után eltávolítja a kijelölt felvételeket. Ha a kijelöltek között folyamatban lévő rögzítés is van, a program előbb leállítja az érintett felvételeket.
- Az Escape bezárja az ablakot.

Ha egy naponta, hetente vagy a hét kijelölt napjain ismétlődő felvételt egyszer ki szeretne hagyni, jelölje ki az indításra váró alkalmat. Nyissa meg a helyi menüt a Shift+F10 billentyűkombinációval, és válassza az Egy alkalom kihagyása parancsot. Jóváhagyás után a program jelzi a következő felvétel időpontját.

Elmaradt, sikertelen vagy részleges felvételnél a helyi menü Felvétel pótlása a műsorarchívumból… parancsával utólag letöltheti az adást. A pótlást a műsor vége után indíthatja el, amíg az adás még elérhető a csatorna archívumában. A letöltéshez szabad szolgáltatói kapcsolatra is szükség van. A program az eredetileg beállított ráhagyással kéri le az adást. Ha a kibővített időszakhoz nem tud letöltési címet meghatározni, a műsor eredeti időpontjaival próbálkozik. A letöltés külön fájlba kerül, így a korábban rögzített műsorrészlet is megmarad.

Az ütemezett felvételek külön beavatkozás nélkül elindulnak, amennyiben a program fut; ez akkor is igaz, ha a főablak a rendszertálcára van minimalizálva. Az ablak tartalma megnyitáskor, valamint minden rögzítés elindulásakor, befejezésekor vagy megszakításakor automatikusan frissül, ezért a Frissítés parancsra csak ritkán van szükség.

A Felvételek > Felvételi kapcsolatok korlátozása… ablakban szolgáltatói fiókonként 1–64 kapcsolatot engedélyezhet a felvételekhez; a 0 érték nem szab további korlátot. A keret meghatározásakor vegye figyelembe a lejátszáshoz és a többi eszköz használatához szükséges kapcsolatokat is. Ez a beállítás nem kérdezi le a szolgáltató tényleges korlátozását. Ütemezéskor a program az azonosított fiókhoz tartozó felvételek legnagyobb egyidejű kapcsolatigényét ellenőrzi. A megadott keret túllépésekor megerősítést kér; ismert keret hiányában a szokásos figyelmeztetést adja az időbeli átfedésről. Ha a keret betelt, új felvétel nem indul el, a folyamatban lévők viszont folytatódnak. A lejátszó helyi pufferét használó rögzítés nem foglal újabb szolgáltatói kapcsolatot. Az egyetlen adatfolyamot engedélyező fiókok meglévő védelmi szabályai továbbra is érvényesek.

A program kilépés előtt megerősítést kér, ha van még indításra váró ütemezett felvétel, mert ezek csak az alkalmazás futása közben indulhatnak el. Ha ennek ellenére kilép, a várakozó felvételek nem indulnak el.

Attól, hogy létrejött egy nem üres fájl, a felvétel még nem feltétlenül sikerült. A megszakadt felvételek Részleges állapotot kapnak, és a már elkészült fájlok megmaradnak; a szándékosan leállított felvétel állapota Felhasználó által leállítva. A sikertelenül, hiányosan vagy egyáltalán nem rögzített sorozatrészt a program egy későbbi adásból ismét időzítheti, ugyanazzal az adással azonban nem próbálkozik újra és újra. A lista frissítése megőrzi a többszörös kijelölést, a törlés megerősítése pedig akkor is közli az érintett elemek számát, ha több, de nem minden bejegyzést jelölt ki.

Ha egy felvétel megszakításának, törlésének vagy ismétlési szabálya módosításának mentése sikertelen, a korábbi ütemezés marad érvényben, és hibaüzenet jelenik meg. Az olvashatatlan ütemezési fájlról a program külön biztonsági másolatot készít, mielőtt új ütemezést mentene. Ha a másolat sem készíthető el, az eredeti fájl védelmében letiltja a módosításokat. Ilyenkor az újraindítás előtt ellenőrizze a szabad tárhelyet és a fájlhozzáférési jogosultságokat.

Windows alatt a Felvételek > Automatikus alvó állapot tiltása rögzítés közben beállítás alapértelmezés szerint be van kapcsolva. A program azt kéri a Windowstól, hogy felvétel közben ne lépjen automatikusan alvó állapotba. A kijelző bekapcsolva tartását nem kéri, és a felhasználó által kezdeményezett altatást – például a laptop fedelének lecsukásakor – nem akadályozza meg.

Az Ébresztés az ütemezett felvételekhez (Windows) beállítás alapértelmezés szerint ki van kapcsolva. Ha engedélyezi, a program a következő felvétel – a kezdés előtti ráhagyással együtt számított – indulása előtt 60 másodperccel kéri a számítógép felébresztését. Ehhez az alkalmazásnak nyitva kell maradnia, a hardvernek és a Windows energiagazdálkodási beállításainak pedig támogatniuk kell az időzített ébresztést. A funkció a kikapcsolt számítógépet nem tudja elindítani. Az ütemezés módosításakor vagy törlésekor az ébresztés is frissül; kilépéskor a program törli az ébresztési időzítőt.

Az Ütemezett felvételek ablak Felvételi ütközések… gombja a kijelölt bejegyzéssel időben átfedő felvételeket sorolja fel, az ütemezési ráhagyást is figyelembe véve. A részletek között a csatorna, a szolgáltatói fiók beállított elnevezése és a tényleges felvételi időszak is szerepel. Az Időpontok módosítása… gomb a meglévő szerkesztőt nyitja meg. Ütközés megerősítésekor szintén áttekintheti ezeket az adatokat, majd az Ütemezés ennek ellenére gombbal folytathatja a műveletet. Ismert felvételi kapcsolati keretnél az összehasonlítás az adott fiókra korlátozódik; ennek hiányában az időbeli átfedéseket mutatja, és nem állítja, hogy azok túllépnek egy szolgáltatói korlátot.

A Felvétel ütemezése időpont alapján ablakban kijelölheti az ismétlés napjait. Meglévő bejegyzésnél az Ütemezett felvételek > Ismétlés a hét kijelölt napjain… paranccsal válassza ki ezeket; ehhez jelöljön ki egyetlen, indításra váró felvételt; sorozatfelvételi szabály nem választható. Ha egyik nap sincs kijelölve, a rögzítés egyszeri. Új felvételnél az első kezdési időpontnak is a kijelölt napok egyikére kell esnie. A további alkalmak a helyi műsoridőpontokat követik, az éjszakába átnyúló időszakot és a ráhagyást is megőrizve. A tavaszi óraátállítás miatt nem létező időszakot a program kihagyja. Az alkalmazást nyitva kell tartani; a meglévő felvételi kapcsolati korlátok továbbra is érvényesek.

A **Másik adásidőpont vagy forrás keresése…** parancs a még el nem indult felvétel helyi menüjéből és a **Felvételi ütközések** ablakból is elérhető. A program a következő 14 nap műsorában keres. A találatok között az eredetivel azonos időben kezdődő adás is szerepelhet, ha más forrásból elérhető. Az **Ugyanaz az epizód** jelzés egyező azonosítókra utal. A program a részek sorszámát is figyelembe veszi, ha az szerepel a műsorújságban. A **Lehetséges ismétlés** felirat azonos című adást jelöl, amelynek a tartalma eltérhet az eredetiétől. Ha a fiókhoz felvételi korlátot állított be, a találat mellett a szükséges egyidejű kapcsolatok száma és a megadott felső határ is szerepel. Jóváhagyás előtt ellenőrizheti a forrást, a csatornát, az időpontot és az esetleges ütközéseket. Ismétlődő felvételnél a módosítás csak a kijelölt alkalomra vonatkozik.

Az **Ütemezett felvételek** ablakban jelöljön ki egy ismétlődő felvételt vagy egy sorozatfelvételt. A Shift+F10 billentyűkombinációval nyissa meg a helyi menüt, majd válassza a **Felvételi szabály szüneteltetése…** parancsot. Adja meg a szünet első és utolsó napját. Az időszak mindkét megadott napot magában foglalja. A program a műsor kezdetének helyi dátumát veszi alapul akkor is, ha a ráhagyás miatt a rögzítés már az előző este elkezdődne. Jóváhagyás előtt ellenőrizheti az első kimaradó felvétel és a szünetet követő első alkalom időpontját, ha ezek az adatok már rendelkezésre állnak. A szünet lejártával a program ismét a szabály szerint rögzít. Ha a megadott időszak vége előtt szeretné visszaállítani az eredeti ütemezést, nyissa meg újra ezt a párbeszédablakot, és jelölje be a **Szüneteltetés megszüntetése** lehetőséget.

A **Kijelölt felvételek időpontjainak exportálása naptárba…** paranccsal több, még el nem kezdődött ütemezett felvétel adatait egyetlen .ics-formátumú naptárfájlba mentheti. A kijelölt tételek között nem lehet szüneteltetés miatt kimaradó alkalom. Minden bejegyzés a rögzítés kezdetét és végét tartalmazza, a beállított ráhagyással együtt.

Az **Ütemezett felvételek** ablakban a Ctrl+F billentyűkombinációval léphet a **Szűrés cím vagy csatorna szerint** mezőre. Az **Ütemezett felvételek nézete** választómezővel tovább szűkítheti a listát. A **Következő 7 nap** nézet a következő hét napban indításra váró felvételeket sorolja fel, a szüneteltetés miatt kimaradó alkalmak nélkül. A **Sikertelen, elmaradt és részleges** nézetben az e három állapot valamelyikével jelölt tételek jelennek meg. A **Szüneteltetésre beállított felvételi szabályok** nézetben azokat az ütemezett felvételeket és sorozatfelvételi szabályokat tekintheti meg, amelyekhez jelenleg érvényes vagy később kezdődő szüneteltetési időszak tartozik. A teljes lista megjelenítéséhez törölje a keresőkifejezést, és válassza az **Összes** nézetet.

### Ütemezési ráhagyás {#schedule-padding}

A műsorok a gyakorlatban nem mindig pontosan a meghirdetett időben kezdődnek vagy fejeződnek be. A Felvételek > Ütemezési ráhagyás… beállítással megadhatja, hány perccel a műsor kezdete előtt induljon el a műsorújság alapján ütemezett felvétel, illetve a tervezett befejezés után mennyi ideig folytatódjon. A kézzel indított vagy kézzel megadott időpontokra ütemezett rögzítéseket ez a beállítás nem érinti. Archív műsor letöltésekor a program szintén a ráhagyással kibővített időszakot kéri le, ha ezt a szolgáltató lehetővé teszi. Az Ütemezett felvételek ablakból indított pótlásnál az adott felvételhez mentett ráhagyást veszi figyelembe. Ha az elkészült fájl rövidebb a műsor várható időtartamánál, ismét megkísérli a letöltést.

Az „Ütemezett felvételek” ablakban nyissa meg egy még el nem indult felvétel helyi menüjét, majd válassza „A kijelölt felvétel ráhagyása…” parancsot. Az első mezőben a műsor kezdete előtti, a másodikban a vége utáni ráhagyást adhatja meg percben. A műsor eredeti kezdési és befejezési időpontja megmarad. Sorozatfelvételnél és ismétlődő időzítésnél külön jelölőnégyzet jelenik meg „A ráhagyás a későbbi alkalmakra is vonatkozzon” felirattal. Alaphelyzetben üres, így a változtatás csak a kijelölt felvételt érinti.

### A számítógép leállítása a felvételek után {#shutdown-after-recordings}

A Felvételek > A számítógép leállítása a felvételek befejezése után lehetőséggel beállíthatja, hogy a számítógép valamennyi folyamatban lévő és ütemezett rögzítés befejeződése után automatikusan kikapcsoljon. A funkció például késő éjszakára ütemezett felvétel esetén lehet hasznos.

Az automatikus leállítás feltétele, hogy ne legyen indításra váró vagy folyamatban lévő felvétel. A program a felvételek előkészítése, a felvételfájlok lezárása és az archív műsorok letöltése közben sem állítja le a számítógépet. Az archív műsorok letöltésének előkészítését is megvárja.

Amikor minden feladat befejeződött, egy ablak 60 másodperces visszaszámlálást jelenít meg. A fókusz a Leállítás megszakítása gombra kerül, így az Enter vagy az Escape megnyomásával megszakíthatja a visszaszámlálást. A Leállítás most paranccsal kihagyhatja a visszaszámlálás hátralévő részét. A program a tényleges leállítás előtt ismét ellenőrzi a feltételeket; ha időközben újabb felvétel vagy letöltés miatt már nem teljesülnek, elhalasztja a leállítást. A beállítás a leállítás végrehajtása vagy a visszaszámlálás kézi megszakítása után automatikusan kikapcsol.

## Átküldés {#casting}

Az átküldéssel a helyi hálózaton található televízión, hangszórón vagy más lejátszóeszközön folytathatja egy csatorna lejátszását. A támogatott eszközök közé tartoznak a Chromecast- és más Google Cast-eszközök, az AirPlay-hangszórók, a DLNA- és UPnP-megjelenítők, a Sonos-hangszórók, a Roku-lejátszók, valamint a Kodi.

A Fájl > Átküldés ide… parancs megkeresi a hálózaton elérhető eszközöket, majd típusukkal együtt felsorolja őket. Jelölje ki a kívánt eszközt, és válassza a Kapcsolódás parancsot. Sikeres kapcsolódás után indítsa el a kívánt csatornát; annak lejátszása a kiválasztott készüléken kezdődik meg. A hangszórók – például az AirPlay- és Sonos-eszközök – csak a csatorna hangját játsszák le. A kapcsolat megszakításához válassza ismét a Fájl > Átküldés ide… parancsot.

A beépített lejátszó Átküldés gombja és Ctrl+C billentyűparancsa, valamint a főablak Lejátszó > Átküldés / kapcsolódás… (Ctrl+Shift+C) parancsa az éppen játszott tartalmat küldi át. Ha még nincs kapcsolat, előbb ki kell választania a fogadó eszközt. Sikeres átküldés után a beépített lejátszás leáll, és a lejátszóablak elrejtőzik.

Az átküldéshez a számítógépnek és a fogadó eszköznek ugyanahhoz a helyi hálózathoz kell kapcsolódnia.

## Fiókadatok {#account-info}

A Fájl > Fiókadatok (Ctrl+Shift+A) megjeleníti az Xtream Codes- és Stalker Portal-fiókok állapotát. A részletekből megtudhatja, hogy a fiók aktív-e, mikor jár le, hány nap van még hátra az érvényességéből, illetve próbafiókról van-e szó. Emellett az engedélyezett és az éppen használt párhuzamos kapcsolatok száma is megjelenik. A program a lejátszási listák internetes címeiből felismert fiókokat is felsorolja.

Válasszon fiókot a listából; a részletes adatok az alatta található, csak olvasható mezőben jelennek meg. A Frissítés ismét lekéri az adatokat a szolgáltatótól, az Adatok másolása pedig a vágólapra helyezi őket. A program soha nem jeleníti meg a jelszavakat.

## Beállítások {#options}

A Beállítások menü a program működését szabályozó lehetőségeket tartalmazza. A program minden változtatást azonnal elment.

- Használandó médialejátszó: lásd a Médialejátszó című részt.
- Előnyben részesített hangsáv: lásd az azonos című szakaszt.
- Nyelv: lásd a Nyelv című részt.
- Minimalizálás a rendszertálcára: lásd a Rendszertálca című részt.
- Lejátszó megjelenítése az Enter lenyomására: ha engedélyezve van, csatorna indításakor megjelenik a beépített lejátszó ablaka. Kikapcsolt állapotban a lejátszás elindul, miközben a fókusz a csatornalistán marad.
- Az adás URL-címének megjelenítése: engedélyezésekor a főablakban az Epizódleírás után megjelenik az adás URL-címét tartalmazó mező.
- Frissítések automatikus keresése: lásd a Frissítések című részt.
- Automatikus bemondások: meghatározhatja a lejátszással és a csatornákkal kapcsolatos tájékoztatás részletességét. A választható szintek: Nincs, Csak hibák, Fontos események és Részletes állapotjelentés. Ugyanebben az almenüben külön-külön is engedélyezheti vagy letilthatja a Lejátszás, a Feliratok és a Műsorújság eseményeihez tartozó bemondásokat.
- Billentyűparancsok: megnyitáskor a magyar parancsnevek és a hozzájuk rendelt billentyűkombinációk között kereshet; üres keresőkifejezéssel valamennyi módosítható művelet megjelenik. A beépített lejátszó parancsait külön jelölés azonosítja. Módosíthatja az egyes műveletekhez rendelt billentyűkombinációt. A program nem fogad el ütköző hozzárendeléseket. Mentés után indítsa újra az alkalmazást.
- A Beállítások exportálása paranccsal titkosított biztonsági mentést készíthet a lejátszási listákról, a műsorújság-forrásokról, a kedvencekről, az elnevezett kedvenclistákról és az egyéni beállításokról. A mentés tartalmazza a felvételek ütemezési adatait, a műsorkezdési értesítéseket, a mentett műsorkereséseket és azok korábbi találatainak adatait is. Visszaállításukra a Beállítások importálása szolgál. Őrizze meg a mentés jelszavát: a visszaállításhoz szükség lesz rá. A mentés a médiafájlokat nem tartalmazza. Az importálás először elmagyarázza és elmenti a jelenlegi beállítások ellenőrzött, titkosított helyreállítási másolatát egy Ön által létrehozott új jelszóval, majd megkérdezi az importálandó biztonsági mentés meglévő jelszavát; a lemondás változatlanul hagyja a beállításokat.

### Nyelv {#language}

A Beállítások > Nyelv menüpontban választhatja ki a program felületi nyelvét. Az Automatikus beállítás a Windows vagy az asztali környezet nyelvét követi; ha ahhoz nem érhető el fordítás, a program angolul jelenik meg. Az új nyelv teljes körű alkalmazásához újra kell indítani a programot.

A program angol, spanyol, arab, brazíliai portugál, francia, német, orosz, török, olasz, lengyel, hindi, egyszerűsített kínai, japán és magyar nyelven érhető el. A fordítások javítását és új nyelvek hozzáadását a fejlesztő örömmel fogadja; további részletekért lásd a Segítségkérés című részt.

### Rendszertálca {#system-tray}

Ha a Beállítások > Minimalizálás a rendszertálcára lehetőség engedélyezve van, a főablak bezárásakor vagy minimalizálásakor az alkalmazás nem lép ki, hanem az értesítési területen fut tovább. Így az ütemezett felvételek a háttérben is elindulhatnak és folytatódhatnak. A rendszertálca ikonjának aktiválásával újból megjelenítheti a főablakot. Az ikon helyi menüjében többek között az Ablak visszaállítása, a Lejátszásvezérlők, folyamatban lévő felvétel esetén a Rögzítések leállítása, valamint a Kilépés található. A Kilépés parancs a program teljes bezárását kezdeményezi. Az alkalmazás szükség esetén figyelmeztet a folyamatban lévő rögzítésekre és letöltésekre, az indításra váró felvételekre, valamint a még esedékes műsorkezdési értesítésekre. Az ütemezett felvételeknél a cím mellett a helyi idő szerinti felvételi időszak is megjelenik. A megerősítő kérdéseknél elutasíthatja a kilépést.

A program teljes bezárásához használja a Fájl > Kilépés (Ctrl+Q) parancsot.

## Frissítések {#updates}

Windows alatt a program képes önmagát frissíteni. A Súgó > Frissítések keresése… paranccsal azonnal ellenőrizheti, hogy elérhető-e új verzió. A Beállítások > Frissítések automatikus keresése beállítás engedélyezésekor a program ugyanezt időnként a háttérben is elvégzi.

Ha új verzió érhető el, a program ismerteti a változásokat, majd megkérdezi, kívánja-e telepíteni. A letöltött csomagot a telepítés megkezdése előtt ellenőrzi. A frissítés teljes folyamata alatt egyetlen ablak látható, amely minden lépésnél közli, mi történik. Letöltés közben a Mégse gombbal szakíthatja meg a műveletet. Az ablak a program bezárása és a telepítés során sem tűnik el, végül pedig értesít az új verzió elindulásáról. A beállítások, a kedvencek és a felvételek megmaradnak.

Linux alatt az új csomagot a korábbi verzió fölé kell telepíteni.

A Súgó > Újdonságok parancs verziónként, a legfrissebbel kezdve sorolja fel a változásokat. A szakaszcímek mindig a felület nyelvén olvashatók. A három legutóbbi verzió jegyzetei fordítás után magyarul jelennek meg. A fordítás esetenként csak röviddel az adott kiadás közzététele után készül el; addig, valamint a régebbi verzióknál a jegyzetek angolul olvashatók. A háromnál régebbi kiadások jegyzetei alapértelmezés szerint rejtve vannak; a „Régebbi kiadások megjelenítése (angolul)” gombbal lehet őket megjeleníteni, majd ismét elrejteni.

## Hibaelhárítás {#troubleshooting}

- A Súgó > Naplómappa megnyitása paranccsal az alkalmazás naplóihoz férhet hozzá. Itt találja például a műsorújság importálásakor készült bejegyzéseket. Egy adott felvétel naplófájlját a felvételi mappa logs almappájában keresse. A Felvételek > Felvételi problémák időpontjai parancs a legutóbbi felvételi napló időponthoz köthető hibáit és figyelmeztetéseit mutatja. Ha egy korábbi felvételt szeretne ellenőrizni, a Felvételtárban jelölje ki a fájlt, és ott nyomja meg az ugyanilyen nevű gombot.
- A Súgó > Napló- és hibakeresési adatok másolása olyan jelentést helyez a vágólapra, amely tartalmazza a program verzióját, a rendszer alapadatait és a legutóbbi naplósorokat. Ez közvetlenül beilleszthető egy hibajelentésbe. A program a másoláskor kiszűri a felismerhető hozzáférési adatokat tartalmazó naplósorokat; helyüket a [***] jelölés mutatja. A helyi napló változatlan marad. A szűrés nem garantálja minden bizalmas adat felismerését, ezért nyilvános megosztás előtt mindig ellenőrizze a jelentés tartalmát.

Gyakori problémák:

- A csatorna nem játszható le: sok szolgáltató fiókonként egyszerre csak egy adatfolyamot engedélyez. Állítsa le az ugyanahhoz a fiókhoz tartozó egyéb lejátszást, rögzítést vagy letöltést, majd próbálja újra.
- Egy csatornához nem jelenik meg műsorújság: ellenőrizze, hogy valamelyik beállított műsorújság-forrás tartalmazza-e az adott csatornát, majd importálja újra az adatokat.
- A lejátszás akadozik: a beépített lejátszó automatikusan szabályozza a pufferelést. Ha nagyobb puffert szeretne, az iptvclient.conf fájlban növelheti az internal_player_buffer_seconds és az internal_player_max_buffer_seconds értékét.
- A Műsorarchívum azt jelzi, hogy egy műsor nem érhető el: a műsor valószínűleg már kívül esik a szolgáltató által megőrzött időszakon.

## Billentyűparancsok {#keyboard-shortcuts}

A program bármely részén:

- F1: az éppen használt kezelőelemhez vagy funkcióhoz tartozó súgó megnyitása.

A főablakban:

- Ctrl+M: Lejátszási lista kezelése.
- Ctrl+E: Műsorújság kezelése.
- Ctrl+I: Műsorújság importálása az adatbázisba.
- Ctrl+W: Most adásban.
- Ctrl+Shift+A: Fiókadatok.
- Ctrl+D: a kijelölt csatorna hozzáadása a kedvencekhez, illetve eltávolítása onnan.
- Delete: eltávolítja a kijelölt csatornát a Kedvencek kategóriából.
- Ctrl+Shift+R: a kijelölt csatorna rögzítésének elindítása vagy leállítása.
- Ctrl+Shift+D: a folyamatban lévő archív műsorletöltések ablakainak megjelenítése.
- Ctrl+Shift+J: a beépített lejátszó megjelenítése.
- Ctrl+0: visszatérés az előző csatornához. Ctrl+H: választás a legutóbb lejátszott csatornák közül. Ctrl+G: csatornaszám megadása.
- Ctrl+Shift+I: az aktuális és a következő műsor, valamint a rögzítés állapotának bemondása.
- Ctrl+Shift+P: lejátszás vagy szünet a beépített lejátszóban.
- Ctrl+Shift+S: a beépített lejátszó leállítása.
- Ctrl+Shift+C: átküldés vagy kapcsolódás.
- Ctrl+Shift+M: némítás be- vagy kikapcsolása.
- Ctrl+Fel és Ctrl+Le: a beépített lejátszó hangerejének módosítása.
- Enter: a kijelölt csatorna lejátszása.
- Alkalmazásgomb vagy Shift+F10: a kijelölt csatorna helyi menüjének megnyitása.
- Ctrl+Q: kilépés a programból.

A beépített lejátszóban:

- Szóköz: a fókuszban lévő gomb aktiválása, például a Szünet megnyomása.
- Ctrl+P: lejátszás vagy szünet.
- Ctrl+S: leállítás.
- Ctrl+R: rögzítés indítása vagy leállítása.
- Fel és Le nyílbillentyű: a hangerő módosítása 2 százalékpontos lépésekben; a Ctrl nyomva tartásával 5 százalékponttal változtathatja.
- A: következő hangsáv.
- S: váltás a feliratsávok között. I: tájékoztatás az éppen játszott műsorról. Shift+S: a feliratok automatikus felolvasásának kapcsolása. C: az aktuális szöveg meghallgatása. Page Up és Page Down: lépkedés a már megjelent bejegyzések között visszafelé, illetve előre.
- D: hangkimeneti eszköz kiválasztása.
- Ctrl+C: átküldés.
- F11: teljes képernyő be- vagy kikapcsolása; az Escape visszatér az ablakos nézethez.
- Ctrl+W: a lejátszóablak elrejtése.
- Ctrl+Q: a lejátszó bezárása.
- Ctrl+Bal és Ctrl+Jobb: igény szerinti tartalomban vagy helyi felvételben ugrás 10 másodperccel vissza, illetve előre.
- Ctrl+Shift+Bal és Ctrl+Shift+Jobb: igény szerinti tartalomban vagy helyi felvételben ugrás 60 másodperccel vissza, illetve előre.
- Ctrl+T: igény szerinti tartalomban vagy helyi felvételben ugrás a megadott időpontra.
- T: igény szerinti tartalom vagy helyi felvétel lejátszásakor az eltelt idő, a teljes időtartam és a hátralévő idő bemondása.
- M: némítás be- vagy kikapcsolása.
- Ctrl+PageUp és Ctrl+PageDown: váltás az előző, illetve a következő epizódra.
- Ctrl+Shift+T: a felirat időzítésének módosítása.

A „Lejátszási lista kezelése” és a „Műsorújság kezelése” ablakban, a forráslistákon:

- F2: átnevezés.
- Delete: törlés.

## Segítségkérés {#support}

Kérdésekhez, hibajelentésekhez és a kiadásokkal kapcsolatos hírekhez az alábbi csatornákat használhatja:

- SerrebiProjects Telegram-csoport: https://t.me/SerrebiProjects
- Hibajelentések és javaslatok a Forgejo felületén: https://git.serrebiradio.com/serrebi/Accessible-IPTV-Client/issues
- Hibajelentések és javaslatok a GitHubon: https://github.com/serrebidev/Accessible-IPTV-Client/issues

A Súgó > Névjegy… megjeleníti az éppen használt verziót, és hivatkozásokat tartalmaz a Telegram-csoporthoz, valamint a projekt Forgejo- és GitHub-oldalához. Hibajelentés készítésekor a Súgó > Napló- és hibakeresési adatok másolása paranccsal a kivizsgáláshoz szükséges technikai adatokat is a vágólapra helyezheti. A Súgó > Probléma bejelentése a GitHubon… parancs címet és leírást kér, majd a böngészőben megnyitja az új hibajegy űrlapját a megadott adatokkal. A program feltünteti az alkalmazás verzióját és a rendszer adatait is. A beküldéshez jelentkezzen be a GitHubra, majd nyomja meg a „Create” gombot.

Ha a hibabejelentő űrlap nem nyílik meg a böngészőben, válassza az **Újrapróbálkozás** gombot. A **Bejelentés másolása** gomb a beírt címet és leírást egyaránt a vágólapra helyezi.

## Lejátszás, ütemezés és biztonsági mentés {#personal-tools}

Az ütemezett felvételek elindításához, a műsorkezdési értesítések megjelenítéséhez és a mentett műsorkeresések új találatainak jelzéséhez az alkalmazásnak futnia kell. A műsorkezdési értesítések és a keresési találatok jelzése nem ébreszti fel az alvó számítógépet. Az ütemezett felvételekhez Windows alatt külön engedélyezhető az ébresztés; feltételeit az Ütemezett felvételek című szakasz ismerteti.

- A Felvételek > Felvétel ütemezése időpont alapján… paranccsal műsorújság nélkül ütemezheti a kijelölt csatorna rögzítését. A helyi dátumot és időt ÉÉÉÉ-HH-NN ÓÓ:PP formátumban adja meg. A kézzel megadott időpontokhoz a program nem ad hozzá ütemezési ráhagyást. Őszi óraátállításkor a kétszer előforduló időpontok közül ki kell választania a megfelelőt; a tavaszi óraátállítás miatt kimaradó időpontot a program nem fogadja el. Az Ütemezett felvételek ablak Időpontok módosítása… gombjával egy még el nem indult felvétel kezdését és befejezését, illetve egy folyamatban lévő felvétel befejezési időpontját módosíthatja. A kapcsolatigény miatti ütközések megerősítést igényelnek az Ütemezett felvételek című szakaszban ismertetett szabályok szerint. A felvétel időtartama legfeljebb hét nap lehet.
- Igény szerinti tartalom vagy helyi felvétel lejátszásakor a Ctrl+Bal és a Ctrl+Jobb 10 másodperccel, a Ctrl+Shift+Bal és a Ctrl+Shift+Jobb 60 másodperccel ugrik vissza, illetve előre. A Ctrl+T megnyitja az Ugrás időpontra… ablakot. Az időpontot másodpercben, PP:MM vagy ÓÓ:PP:MM formátumban adhatja meg. A T bemondja az eltelt időt, a teljes időtartamot és a hátralévő időt. Ezek a műveletek a lejátszó Lejátszás menüjéből is elérhetők, billentyűparancsaik pedig módosíthatók. Az ugráshoz ismert időtartamú, az időpontra ugrást támogató adatfolyam szükséges. Az élő adás visszatekerését a Beépített lejátszó című szakasz ismerteti.
- A Nézet > Kedvenclisták… paranccsal legfeljebb 50 elnevezett listát kezelhet, listánként legfeljebb 2000 csatornával. Ezek a listák a Kedvencek kategóriától függetlenek. Csatorna hozzáadásához előbb jelölje ki azt a főablakban, majd nyissa meg a Kedvenclisták ablakot, válassza ki a kívánt listát, és használja a Kijelölt csatorna hozzáadása gombot. A csatornák sorrendjét a Feljebb helyezés és a Lejjebb helyezés gombbal, illetve a Ctrl+Fel és a Ctrl+Le billentyűkombinációval módosíthatja. Az átmenetileg elérhetetlenné vált csatorna helye megmarad a listában. Ha a csatorna ismét elérhető, innen újra elindíthatja a lejátszást.
- Ha egy elérhetetlenné vált kedvenchez másik csatornát szeretne rendelni, jelölje ki a bejegyzést a saját kedvenclistájában, majd nyomja meg a Másik csatorna hozzárendelése… gombot. Írja be a hozzárendelendő csatorna nevét vagy annak egy részét. A találatok között a csoport, a műsorújság-azonosító és a forrás neve is segíthet megkülönböztetni az azonos nevű csatornákat. Válassza ki a megfelelőt, majd nyomja meg az OK gombot. Az új csatorna a régi helyére kerül a listában.
- A Nézet > Mentett műsorkeresések… paranccsal legfeljebb 30 keresést tárolhat. A keresés a műsorcímekre, igény szerint a leírásokra is kiterjed. Kereshet az összes csatorna, a főablakban kijelölt csatorna vagy egy elnevezett kedvenclista csatornáinak műsorai között. Kedvenclista választásakor a keresés a listában akkor szereplő csatornákat jegyzi meg; a lista későbbi módosításait nem követi automatikusan. A program a műsorújság importálása után és 15 percenként keres egyezéseket a következő 14 nap műsoraiban. Keresésenként legfeljebb 500 találatot jelenít meg; ha ennél több egyezés lenne, pontosítsa a keresőkifejezést. Az új találatok bemondását az Automatikus bemondások beállításai szabályozzák. A találatokhoz műsorkezdési értesítést kérhet, illetve felvételt ütemezhet.
- A Beállítások exportálása… parancs a beállítások mellett a felvételek ütemezési adatait, a műsorkezdési értesítéseket, a mentett műsorkereséseket és azok korábbi találatainak adatait is titkosítva menti. A médiafájlok nem kerülnek bele a mentésbe. A Beállítások importálása… parancs visszaállítás előtt megjeleníti a lecserélendő felvételi bejegyzések és műsorkezdési értesítések számát. Jóváhagyás után az alkalmazás bezárul; a visszaállítás befejezéséhez indítsa el újra. A visszaállítás előtt fejezze be a folyamatban lévő rögzítéseket és letöltéseket. Azok a felvételek, amelyek kezdési időpontja már elmúlt, illetve amelyek a mentés készítésekor folyamatban voltak, nem indulnak újra. A régebbi formátumú mentések csak a beállításokat cserélik le; a helyben tárolt felvételi ütemezések és műsorkezdési értesítések megmaradnak. Importálás előtt a jelenlegi beállítások ellenőrzött, titkosított helyreállítási másolata a saját új jelszavával mentődik el; csak ezután választhatja ki a biztonsági mentést, és adhatja meg annak meglévő jelszavát. Az üres vagy nem egyező jelszavak javíthatók és újra próbálhatók, vagy a beállítások megváltoztatása nélkül lemondhatók.

A Nézet > Értesítési előzmények… ablak a program értesítési sorába került legutóbbi 200 üzenetet őrzi meg az aktuális munkamenetben. Válasszon ki egy bejegyzést a Részletek mező elolvasásához; a Frissítés aktualizálja a listát, az Adatok másolása pedig a kijelölt üzenet szövegét másolja a vágólapra. Az előzményekben és a másolt szövegben a program elfedi az URL-ekben és a bejelentkezési adatokat tartalmazó sorokban felismerhető hitelesítési adatokat. Ez nem garantálja, hogy egy tetszőleges üzenet minden személyes adata rejtve marad. Az Előzmények törlése megerősítést kér. Az előzmények az alkalmazás bezárásakor elvesznek; a meglévő naplófájlokat ez a funkció nem módosítja.

A műsorkezdési értesítések mentése, a műsorkeresések találati előzményeinek írása, valamint a biztonsági mentés titkosítása és fájlműveletei a háttérben történnek. Sikertelen íráskor a korábban mentett adatok megmaradnak. A hibás értesítési vagy felvételi állapotbejegyzéseket a program az eredeti fájl biztonsági másolatának elkészítése után hagyja ki. Ha a másolat nem készíthető el, az eredeti fájl védelmében letiltja a módosításokat. A felvételek kísérőadatainak olvasását és írását azonos méretkorlát szabályozza; a korlátot meghaladó új nyilvántartás nem írja felül a korábbit.
