<!--
Accessible IPTV Client Kullanım Kılavuzu, Türkçe. İngilizce kaynak
docs/help/en.md dosyasındadır. Çevirmenler için not: {#topic ID}
tanımlayıcılarını olduğu gibi bırakın; yalnızca başlık metnini çevirin.
Henüz çevrilmemiş bir bölüm atlanabilir; F1 o zaman İngilizce bölümü açar.
-->

# Accessible IPTV Client Kullanım Kılavuzu {#user-guide}

Accessible IPTV Client, IPTV sağlayıcılarından canlı televizyon, radyo ve isteğe bağlı video oynatır. Klavye ve NVDA, JAWS, Narrator ve Orca gibi ekran okuyucular için tasarlanmıştır ve çok büyük oynatma listeleri ile program rehberleriyle başa çıkar.

Bu kılavuz programın her bölümünü açıklar. Programın herhangi bir yerinde F1'e basın; kılavuz o an kullandığınız şeyin bölümünde açılır.

## Bu kılavuzu kullanma {#using-help}

Kılavuz penceresinin dört bölümü vardır, sekme sırasıyla:

- Konular: bölüm listesi. Ok tuşlarıyla gezinmek kılavuz metnini o bölüme taşır. Doğrudan metne girmek için Enter'a basın.
- Kılavuz metni: kılavuzun tamamı tek bir salt okunur belge olarak. Ok tuşlarıyla ya da ekran okuyucunuzun sürekli okuma komutuyla okuyun; metni seçmek ve kopyalamak her belgedeki gibi çalışır.
- Bul: bir kelime yazın ve geçtiği bir sonraki yere atlamak için Enter'a basın.
- Kapat.

Kılavuz penceresindeki tuşlar:

- Ctrl+F: Bul alanına gitmek.
- F3: bir sonraki eşleşmeyi bulmak. Shift+F3: öncekini bulmak.
- F1: bu bölüme geri dönmek.
- Escape: kılavuzu kapatmak ve neredeyseniz oraya dönmek.

F1 bağlama duyarlıdır. Bir menü öğesinde, bir pencerede, yerleşik oynatıcıda ya da ana pencerenin bir denetiminde basıldığında, kılavuzu o öğenin bölümünde açar. Henüz bir bölüm yazılmamış yerlerde kılavuz başında açılır. Yardım > Kullanım Kılavuzu her zaman başında açar.

Kılavuz programın parçasıdır, bu yüzden internet bağlantısı olmadan çalışır. Bir çevirisi varsa programın arayüz dilinde, yoksa İngilizce gösterilir.

## İlk adımlar {#getting-started}

1. Dosya > Oynatma listesi yöneticisi (Ctrl+M) penceresini açın ve sağlayıcınızı ekleyin: bir M3U oynatma listesi dosyası ya da adresi, bir Xtream Codes hesabı, ya da bir Stalker Portal hesabı. Tamam'ı seçin. Kanallar arka planda yüklenir.
2. Sağlayıcınız size program rehberi (EPG) adresi veriyorsa, Dosya > EPG Yöneticisi (Ctrl+E) içine ekleyin. Xtream Codes hesabı olanlar sizin için ekleyebilir.
3. Rehberi Dosya > EPG'yi veritabanına aktar (Ctrl+I) ile içe aktarın. Bu arka planda çalışır ve bitince haber verir.
4. Bir kategori seçin, bir kanal seçin ve oynatmak için Enter'a basın.

Oynatma listeleriniz, rehber kaynaklarınız ve ayarlarınız oturumlar arasında saklanır, bunu yalnızca bir kez yapmanız gerekir.

## Ana pencere {#main-window}

Ana pencerede kanallara göz atar ve oynatırsınız. Tab, denetimleri arasında bu sırayla gezinir; Shift+Tab geriye gider:

1. Çalma listesi görünümü: hangi oynatma listesine bakılacağı.
2. Kategoriler: kanal grupları.
3. Ara: kanal listesini süzer.
4. Kanallar: seçili kategorinin kanalları, ya da arama sonuçları.
5. Bölüm açıklaması: vurgulanan kanalda şimdi ne yayınlandığı.
6. Yayın URL'si: vurgulanan kanalın adresi; yalnızca Seçenekler > Yayın URL'sini göster açıkken görünür.

Son denetimden sonra Tab ilkine döner.

Linux'ta bu kılavuzun anlattığı menüler pencerenin üstündeki Menü düğmesinin altındadır.

### Çalma listesi görünümü {#playlist-view}

Birden fazla oynatma listeniz varsa, Çalma listesi görünümü listesi kategorilerin ve kanalların neyi göstereceğini seçer: tüm oynatma listeleri ya da tek biri. Seçiminiz hatırlanır.

### Kategoriler {#categories}

Kategori listesi, oynatma listelerinizdeki kanal gruplarını tutar. İlk satırları Tüm kanallar ve, bazılarını ekledikten sonra, Sık kullanılanlar'dır. Her satır kaç kanal içerdiğini söyler.

- Yukarı ve Aşağı oklar kanal listesini değiştirmeden kategoriler arasında gezinir; böylece önce onları dinleyebilirsiniz.
- Enter vurgulanan kategoriyi açar ve kanal listesine geçer.
- Tab vurgulanan kategoriyi açar ve Ara alanına geçer.
- Sol ve Sağ oklar, alt grupları olan bir kategoriyi kapatır ve açar.

Bir kategoride Uygulamalar tuşu ya da Shift+F10, Gizle ve Kategorileri seç komutlarını sunar. Gizli bir kategori kategori listesinde, Tüm kanallar'da ve aramalarda yer almaz; sık kullanılan kanalları Sık kullanılanlar'da kalır. Görünüm > Kategorileri seç, her kategoriyi bir onay kutusuyla listeler; böylece birçoğunu tek seferde gizleyebilir ya da gösterebilirsiniz. Canlı kanalların ve isteğe bağlı videonun ayrı listeleri vardır.

### Arama {#search}

Kanal adını veya bir bölümünü yazıp Enter ya da Tab tuşuna basın. Kategorinin tamamını yeniden görmek için alanı temizleyip Enter tuşuna basın. Yayındaki bir programı adına göre aramak için Ctrl+W tuşlarına basıp filtreyi kullanın.

### Kanal listesi {#channel-list}

Kanal listesi, seçili kategorinin ya da aramanın kanallarını gösterir.

- Enter vurgulanan kanalı oynatır.
- Uygulamalar tuşu, Shift+F10 ya da sağ tıklama kanalın menüsünü açar: Oynat, Sık kullanılanlara ekle ya da Sık kullanılanlardan kaldır, Kaydet ya da Kaydı durdur, Kayıt zamanla, EPG'yi görüntüle..., ve arşivi olan kanallar için Geri izleme.
- Ctrl+D kanalı sık kullanılanlara ekler ya da kaldırır. Sık kullanılanlar kategorisinde Delete kaldırır.
- Ctrl+Shift+R kanalın kaydını başlatır; yeniden basıldığında durdurur.
- Ctrl+G bir kanal numarası ister ve eşleşen kanalı oynatır. Ctrl+0 önceki kanala döner ve Ctrl+H Son İzlenenleri açar.
- Ctrl+Shift+I, odağı hareket ettirmeden mevcut kanalı, program zamanlarını, sonraki programı ve kayıt durumunu duyurur.

Sık kullanılan kanallar "(Sık kullanılan)" olarak işaretlenir ve her satır, rehberde varsa şu an yayında olan programı da adlandırır. Bir arama program da bulduysa, satırları programı ve onun yayınlandığı kanalı adlandırır.

Ctrl+Page Down ve Ctrl+Page Up ekrandaki listenin sonraki ve önceki kanalını oynatır. Görünüm > Kanalları sırala, listeyi oynatma listesi sırasına, ada ya da kanal numarasına göre dizer veya en yeni filmleri ve dizileri başa alır.

### Bölüm açıklaması ve yayın URL'si {#episode-description}

Kanal listesinden Tab, Bölüm açıklamasına ulaşır: vurgulanan kanalda yayında olan program, saatleri ve açıklamasıyla, ve sonra ne geleceği. Shift+Tab doğrudan kanal listesine döner. Metin vurgulanan kanalı izler.

Seçenekler > Yayın URL'sini göster açıkken, Yayın URL'si alanı bir Tab sonra gelir. Kanalın adresini gösterir; sorun bildirirken yardımcı olabilir. Çoğu insan onu kapalı bırakır.

## Sık kullanılanlar {#favorites}

Sık kullanılanlar, en çok izlediğiniz kanalları tek yerde tutar. Bir kanalda Ctrl+D'ye basın, menüsünü kullanın ya da Görünüm > Sık kullanılanlara ekle'yi seçin. Sık kullanılanlar, kategori listesinin başına yakın Sık kullanılanlar kategorisinde görünür; Görünüm > Sık kullanılanlara git sizi oraya götürür.

Bir sık kullanılanı kaldırmak için üzerinde yeniden Ctrl+D'ye basın ya da Sık kullanılanlar kategorisinde Delete'e basın.

Sık kullanılanlar sağlayıcı ve kanala göre saklanır, yayın adresine göre değil; bu yüzden oynatma listesi güncellemesini aşar. Hesabınızla ilgili hiçbir şey onlarla birlikte saklanmaz.

Görünüm > Son İzlenenler, oynattığınız kanalları listeler. Görünüm > Önceki Kanal (Ctrl+0) bundan önce izlediğiniz kanala geri döner.

Favori listelerinde tek bir listeyi kanal sırasını koruyarak dışa aktarabilirsiniz. Akış adresleri ve oturum açma bilgileri dosyaya alınmaz. Diğer bilgisayarda listeyi yeni bir adla içe aktarın. Eşleşmeleri kontrol edin ve birden fazla aday varsa yerel kanalı seçin. Eşleştirilmemiş kanallar yerlerini korur ve daha sonra eşleştirilebilir.

## İstek üzerine video {#video-on-demand}

Görünüm > İstek üzerine video (filmler && diziler), kategori listesini canlı kanallardan sağlayıcınızın filmlerine ve dizilerine çevirir. Kategoriler, sağlayıcının kategorisiyle birlikte Movies ya da Series olarak adlandırılır. Bir dizi seçmek bölümlerini sezon ve bölüm sırasıyla listeler. Bir filmi ya da bölümü oynatmak için Enter'a basın.

Görünüm > Canlı TV && Geri izleme canlı kanallara döner. Geçişte arama alanı temizlenir.

İstek üzerine video, kataloğunu düzgün anlatan Xtream Codes hesaplarıyla en iyi çalışır. Düz M3U listelerinde program filmleri ve dizileri grup adlarından ve bölüm numaralandırmasından tanır.

Oynatıcı > Sonraki Bölümü Otomatik Oynat varsayılan olarak kapalıdır. Açıkken normal biçimde biten bir bölümden sonra, belirlenen sonraki bölüm için on saniyelik geri sayım başlar. Şimdi Oynat hemen başlatır; İptal veya Escape devamı durdurur. Elle durdurma veya erken oynatma hatası bunu başlatmaz. Oynatma veya liste değişikliği geçersiz kalan devam isteğini iptal eder; sonraki bölüm kesin olarak belirlenemiyorsa oynatma biter.

Oynatma > Önceki Bölüm (Ctrl+PageUp) ve Sonraki Bölüm (Ctrl+PageDown) geçerli dizinin bölümleri arasında geçiş yapar. Kısayollar değiştirilebilir. Arama sırasında oynatma sürer. Kullanılamayan veya belirsiz bir bölüme geçilmez. Yeni oynatma ya da liste değişikliği önceki aramayı geçersiz kılar.

İzlemeye Devam Et, isteğe bağlı video veya kayıt türünü seçmenizi sağlar. Yerel konumlar ayrı saklanır. Denetim, yalnızca yapılandırılan klasörleri arka planda tarar ve dosya yolu ile özelliklerinin eşleşmesini gerektirir. Eksik veya değiştirilmiş dosyalar oynatılmaz. Konumları kaldırma veya temizleme yalnızca seçilen türü etkiler.

Kategori listesinin başındaki Tüm filmler ve diziler kataloğun tamamını içerir; bu yüzden oradaki bir arama her kategoriyi kapsar. Ctrl+D bir filmi ya da diziyi Sık kullanılanlar'a ekler; Sık kullanılanlar da artık bir kategori olarak görünür. Bir başlıkta Uygulamalar tuşu ayrıca filmi ya da bölümü kayıtlarınızla birlikte saklayan İndir'i ve sağlayıcıda varsa konuyu, oyuncuları, türü ve puanı okuyan Ayrıntılar'ı sunar.

## Oynatma listesi yöneticisi {#playlist-manager}

Dosya > Oynatma listesi yöneticisi (Ctrl+M) oynatma listesi kaynaklarınızı listeler. Odak listede olarak açılır.

- Dosya ekle: bilgisayarınızda bir M3U ya da M3U8 oynatma listesi.
- URL ekle: bir M3U oynatma listesinin internet adresi.
- Xtream Codes ekle: bir Xtream Codes hesabı.
- Stalker Portal ekle: bir Stalker (MAG) portal hesabı.

Listedeki bir kaynak üzerinde Uygulamalar tuşu ya da Shift+F10 menüsünü açar: URL'yi kopyala, Yeniden adlandır (F2) ve Sil (Delete). Bir kaynağa verdiğiniz ad yalnızca bir etikettir; kaynağı değiştirmez.

Aynı menüdeki Yenile (F5), o oynatma listesini yeniden indirir, kanalları yeniden yükler ve bittiğinde bildirir. Yeni bir oynatma listesi önce Tamam ile kaydedilmelidir. Oynatma listeleri ayrıca program her başladığında ve üç saatte bir yenilenir. Yalnızca vurgulanan oynatma listesi yenilenir; diğerleri kanallarını korur. Tüm oynatma listelerini yenilemek için önce listede Ctrl+A tuşlarına basın.

Değişikliklerinizi korumak için Tamam'ı, atmak için İptal'i seçin. Tamam'dan sonra kanallar yeniden yüklenir.

Aynı menüdeki Düzenle (Ctrl+E) bir kaynağın adresini ya da bir hesabın bilgilerini değiştirir. Düzenlenen hesap sık kullanılanlarını ve gizli kategorilerini korur.

### Xtream Codes hesapları {#xtream-codes}

Bir Xtream Codes hesabı sunucu adresi, kullanıcı adı ve şifre gerektirir; sağlayıcınız verir. Ad, hesap için kendi etiketinizdir. Sağlayıcının program rehberi aynı anda EPG Yöneticisi'ne girsin diye "XMLTV URL'sini otomatik ekle" kutusunu işaretli bırakın.

Xtream Codes hesapları ayrıca istek üzerine video, sağlayıcının sunduğu yerlerde geri izleme ve Dosya > Hesap bilgileri altında hesap durumu verir.

### Stalker Portal hesapları {#stalker-portal}

Bir Stalker Portal hesabı portal adresini ve sağlayıcınızın sizin için kaydettiği MAC adresini gerektirir. Bazı portallar ayrıca kullanıcı adı ve şifre ister. "MAC'i rastgele oluştur" yeni bir MAC adresi uydurur; yalnızca sağlayıcı bir tane seçmenizi istediğinde faydalıdır. "Sağlayıcının XMLTV'sini eklemeyi dene", varsa portalın program rehberini ekler.

## Program rehberi (EPG) {#epg}

Program rehberi, yani EPG, her kanalda şimdi ve sonra ne yayınlandığını söyler. Sağlayıcınızın ya da başka bir kaynağın yayımladığı XMLTV rehber dosyalarından gelir. Program onları yerel bir veritabanına aktarır; bölüm açıklaması, Şimdi yayında, EPG'yi görüntüle..., geri izleme listeleri ve aramalar için bunu kullanır.

Görünüm > Program rehberi ata, seçili canlı kanal için rehber kanalını seçmenizi sağlar. Ad veya rehber kimliğiyle arayın, bir öğe seçin ve Tamam'a basın. Otomatik eşleştirme kullan, elle yapılan atamayı kaldırır. Seçim her oynatma listesi veya sağlayıcı için ayrı kaydedilir; program başlıklarında, rehberde, aramalarda ve zamanlanmış kayıtlarda kullanılır. Seçilen kimlik bir içe aktarmadan sonra kaybolursa atamayı düzeltene veya otomatik eşleştirmeye dönene kadar program bilgileri gösterilmez.

### EPG Yöneticisi {#epg-manager}

Dosya > EPG Yöneticisi (Ctrl+E) rehber kaynaklarınızı listeler.

- Dosya ekle: bilgisayarınızda bir XMLTV dosyası (.xml ya da .xml.gz).
- URL ekle: bir XMLTV rehberinin internet adresi.

Her oynatma listesinin belirttiği EPG'yi de kullan: birçok oynatma listesi kendi EPG'sini ilk satırında belirtir. Bu kutu işaretli olduğu sürece (varsayılan olarak işaretlidir), bu EPG'ler yukarıdaki kaynaklarla birlikte içe aktarılır ve zaten eklediğiniz bir EPG iki kez içe aktarılmaz.

Bir kaynak üzerinde Uygulamalar tuşu ya da Shift+F10 menüsünü açar: URL'yi kopyala, Yeniden adlandır (F2) ve Sil (Delete). Değişikliklerinizi korumak için Tamam'ı seçin.

Düzenle (Ctrl+E) bir rehberin adresini değiştirir. Bir rehberin saatleri sabit bir miktarda yanlışsa Seçenekler > Rehber saat kaydırması onları girdiğiniz dakika kadar öne ya da ileriye alır, ardından rehberleri yeniden içe aktarır.

### Rehberi içe aktarma {#import-epg}

Dosya > EPG'yi veritabanına aktar (Ctrl+I) her rehber kaynağını indirir ve rehber veritabanına yükler. Arka planda çalışır; izlemeye ve göz atmaya devam edebilirsiniz, ve bitince bir ileti haber verir. Büyük rehberler birkaç dakika sürebilir.

Rehber ayrıca zaman zaman kendiliğinden, sessizce tazelenir. Kanallar, rehberle kimlikleri ve adlarıyla eşleşir; kanal adlarındaki alışılmış ülke ve kalite çeşitleriyle birlikte.

İçe aktarılan rehber bir kanalda görünmüyorsa, kaynaklarınızdan birinin onu kapsadığını denetleyin, sonra yeniden içe aktarın. İçe aktarma ayrıntılı bir günlük tutar; bkz. Sorun giderme.

### Şimdi yayında {#whats-on-now}

Saate Göre Yayın Akışı penceresinde yerel tarih ve saati girin. Tüm kanalları, sık kullanılanları veya adlandırılmış bir listeyi seçip Programları Göster düğmesine basın. Her satırda kanal, program adı, başlangıç ve bitiş saatleri yer alır. Seçili program için kayıt ya da hatırlatıcı ayarlayabilirsiniz.

Dosya > Şimdi yayında (Ctrl+W) şu an tüm kanallarda yayında olan her programı "program - kanal" biçiminde listeler.

- Harf yazmak, onlarla başlayan ilk programa atlar.
- Tab Filtre alanına geçer; orada yazmak listeyi eşleşen programlara ya da kanallara daraltır.
- Enter ya da Oynat düğmesi kanalı oynatır.
- Kayıt zamanla, ya da programın menüsü, kaydını zamanlar.
- Escape pencereyi kapatır.

Saate göre yayın rehberinde bir satır seçip Program ayrıntıları komutunu açın. Rehberde varsa açıklamayı, bölüm adını ve numarasını okuyabilirsiniz. Escape ile seçili satıra dönersiniz.

### Kanal rehberi (EPG'yi görüntüle) {#channel-epg}

Bir kanalın menüsündeki EPG'yi görüntüle..., o kanalın programlarını yayında olandan rehberin sonuna kadar listeler. Yayında olan program ilk sırada gelir.

- Tab, liste ile vurgulanan programın açıklaması arasında geçiş yapar.
- Bir programda Uygulamalar tuşu ya da Shift+F10 Kayıt zamanla sunar.
- Escape pencereyi kapatır.

Hatırlatmada 5 Dakika Sonra Yeniden Hatırlat ve başlangıçtan önce Program Başladığında Hatırlat seçenekleri bulunur. Erteleme kaydedilir ve yeniden başlatmada korunur; program bitmeden önce olmalıdır. Kapat bildirimi onaylar. Uygulama çalışmalıdır; hatırlatmalar bilgisayarı uyandırmaz.

Programın bağlam menüsündeki veya seçili hatırlatmadaki Takvime Dışa Aktar komutu bir .ics dosyası kaydeder. Başlığı, kanalı, başlangıç ve bitişi UTC olarak içerir; takvim bunları kendi saat diliminde gösterebilir. Kayıt veya bilgisayar uyandırma planlamaz ve oynatmayı başlatmaz.

Program hatırlatmalarında rehber değişikliklerini inceleyerek eski ve yeni yayın saatlerini karşılaştırın ve istediğiniz değişikliği onaylayın. Ertelenmiş bir uyarının yeni başlangıç saatine göre erteleme süresini koruyabilir veya alışılmış ön bildirim süresine dönebilirsiniz. Rehber güncellemelerinden sonra haberdar olmak için bildirim kutusunu işaretleyin.

## Geri izleme {#catch-up}

Arşiv tutan kanallar, çoktan yayınlanmış programları izlemenizi sağlar. Bu kanalların kanal listesindeki menüsünde Geri izleme bulunur. Kanalın geri izleme penceresini açar; geçmiş programlarını tarih ve saatleriyle listeler.

- Yukarı ve Aşağı oklar programlar arasında gezinir.
- Enter vurgulanan programı oynatır.
- Uygulamalar tuşu ya da Shift+F10 menüsünü açar: Aç, oynatmak için; İndir, dosya olarak kaydetmek için.
- Tab programın açıklamasına geçer ve geri döner.
- Escape pencereyi kapatır.

Geri izlenen bir programı izledikten sonra yerleşik oynatıcıyı kapatınca, aynı programda geri izleme listesine dönersiniz.

Ne kadar geriye gidebileceğiniz sağlayıcınıza bağlıdır, çoğunlukla birkaç gün.

### Geri izleme indirmeleri {#catch-up-downloads}

İndir, geri izlenen bir programı indirme klasörünüze kaydeder (bkz. Kayıtlar); kanal ve programın yayın zamanıyla adlandırılır. Her indirmenin kendi penceresi vardır; ilerleme, geçen süre, kalan süre ve şimdiye kadarki boyut tek bir salt okunur alandadır.

- Escape, ya da pencereyi kapatmak, onu gizler; indirme sürer.
- Görünüm > İndirmeleri göster (Ctrl+Shift+D) indirme pencerelerini geri getirir.
- İptal, onay sorduktan sonra indirmeyi durdurur. İptal edilen indirme devam ettirilemez.

Bir indirme başarısız olursa pencere neden olduğunu söyler ve sorun geçici olabilirse birkaç kez kendiliğinden yeniden dener. Birçok sağlayıcı bir kerede yalnızca bir akışa izin verir; bir indirme reddedilirse aynı hesaptan diğer oynatmayı durdurun.

## Yerleşik oynatıcı {#built-in-player}

Yerleşik oynatıcı kanalları programın içinde oynatır. Bir kanal oynattığınızda açılır; Seçenekler > Enter'a basıldığında oynatıcıyı göster kapalıysa açılmaz; o zaman oynatma pencereyi göstermeden başlar.

Yerleşik oynatıcı VLC üzerinden oynatır, bu yüzden VLC bilgisayarınızda kurulu olmalıdır; program VLC'yi içermez. VLC eksikse, bir kanalı oynatmak sessizce başarısız olmak yerine size bunu söyler: VLC 3.0 veya daha yenisini kurun ve tekrar deneyin.

Denetimleri, sekme sırasıyla: Oynat/Duraklat, Durdur, Kaydet, Yayınla, Tam ekran, Ses düzeyi kaydırıcısı ve Ses parçası seç.

Oynatıcıdaki tuşlar:

- Boşluk: odakta olan düğmeye basar; Oynat/Duraklat üzerinde duraklatır ve sürdürür.
- Ctrl+P: oynatma ya da duraklatma.
- Ctrl+S: durdurma.
- Ctrl+R: izlediğinizi kaydetme, ve o kaydı durdurma.
- Yukarı ve Aşağı oklar: ses düzeyi %2 adımlarla. Ctrl+Yukarı ve Ctrl+Aşağı: %5 adımlarla.
- A: sonraki ses parçası.
- S: Kapalı dahil sonraki altyazı parçası. Oynatma > Altyazılar bir parça seçmenizi veya harici bir altyazı dosyası yüklemenizi sağlar.
- Shift+S: altyazı seslendirmeyi açar veya kapatır.
- C: geçerli altyazıyı ya da son gösterileni okur.
- Page Up ve Page Down: daha önce gösterilen altyazılarda geri gider ve en yenisine kadar yeniden ilerler.
- I: mevcut kanalı, program zamanlarını, sonraki programı ve kayıt durumunu duyurur.
- D: ses çıkış cihazını seçme.
- Ctrl+C: bir cihaza yayınlama.
- F11: tam ekranı açma ya da kapatma. Escape tam ekrandan çıkar.
- Ctrl+W: oynatıcı penceresini gizleme; oynatma sürer.
- Ctrl+Q: oynatıcıyı kapatma ve oynatmayı durdurma.

Aynı komutlar oynatıcının Oynatma menüsündedir. Oynatıcı, canlı akış kesildiğinde kendiliğinden yeniden bağlanır ve seçtiğiniz ses parçasını tutar.

Sesi kapat / aç, oynatmayı veya kaydı duraklatmadan yerleşik oynatıcının sesini kapatır. Varsayılan kısayollar ana pencerede Ctrl+Shift+M, oynatıcıda M'dir; ikisi de klavye kısayolu ayarlarından değiştirilebilir. Kanal değişimlerinde ve yeniden bağlantılarda ses kapalı kalır. Oynatıcı > Her kanalın ses düzeyini hatırla başlangıçta kapalıdır; açıldığında seçtiğiniz ses düzeyini her liste veya sağlayıcı için ayrı hatırlar. Kayıtlı değeri olmayan kanallar oynatıcının genel ses düzeyini kullanır. Bu özellikler ekran okuyucunun ses düzeyini değiştirmez.

Yerleşik oynatıcının Oynatma menüsündeki Adlandırılmış Yer İşareti Ekle, isteğe bağlı içerik veya yerel kaydın geçerli konumunu kaydeder. İçerik içinde gezinme ve bilinen süre gerekir. Adlandırılmış Yer İşaretleri geçerli içeriğin işaretlerini listeler: Enter veya Yer İşaretine Git konuma gider; Yeniden Adlandır ve Sil seçili girdiyi yönetir. Aynı içerikte adlar benzersiz olmalıdır. Otomatik sürdürme konumundan bağımsız olarak toplam 1000 yer işareti kaydedilebilir.

Yerel arabellek etkinken Oynatma > Son dakikaları kaydet, seçtiğiniz bölümü yeni bir MPEG-TS dosyasına kaydeder. Süreyi saniye olarak girip bir dosya adı seçin. Tam parçalar kullanıldığı için kayıt biraz daha erken başlayabilir. Dışa aktarmayı iptal edebilirsiniz.

N ve P, ana penceredeki listenin sonraki ve önceki kanalını oynatır. Shift+I, görüntü boyutunu, video ve ses biçimlerini ve arabelleği içeren Yayın bilgileri'ni açar. Oynatma menüsünde Ses gecikmesi, geçerli yayında görüntünün önünde ya da gerisinde kalan sesi düzeltir; Görüntü biçimi ise esnetilmiş ya da sıkıştırılmış bir görüntüyü oynatıcıyı kapatana kadar değiştirir.

### Ses parçaları {#audio-tracks}

Kanallar birkaç ses parçası taşıyabilir: başka diller ya da sesli betimleme gibi. Sonraki parçaya geçmek için A'ya basın, Oynatma > Ses parçası'nı kullanın ya da Tab ile Ses parçası seç'e gidin; o, oynayan parçayı her zaman adlandırır.

Seçtiğiniz bir parça o kanal için hatırlanır ve gelecek sefer geri gelir. Otomatik seçim için bkz. Tercih edilen ses parçası.

### Altyazı seslendirme {#subtitle-speech}

Yerel bir MKV kaydı oynatılırken oynatma menüsünden **Gömülü altyazı parçasını seslendir** seçeneğini açıp dili ve parçayı seçin. Altyazı seslendirme açıksa metin kayıtla eş zamanlı okunur. Geçerli veya önceki altyazıyı tekrar dinleyebilirsiniz. Görüntü tabanlı parçalar listede belirtilir. Altyazı kaynağını değiştirmek veya oynatmayı durdurmak bu parçanın seslendirilmesini sonlandırır.

Akış sağladığında altyazı metni videoda görünür. Oynatma > Altyazı Dosyasını Yükle harici bir altyazı dosyasını kabul eder. Oynatma > Altyazıları seslendir (Shift+S) seçeneğini açtığınızda seçili ses, yüklenen SRT, ASS, SSA veya WebVTT dosyasındaki her altyazıyı göründüğü anda okur; oynatıcı penceresi gizliyken de. Geçerli altyazı ayrıca oynatıcı denetimlerinin sonunda metin olarak gösterilir. Yerleşik oynatıcı, akışın kendisiyle gelen altyazıları henüz seslendiremez.

Oynatma > Geçerli altyazıyı oku (C), ekrandaki altyazıyı, ekranda altyazı yoksa son gösterileni okur. Oynatma > Önceki altyazı (Page Up) ve Sonraki altyazı (Page Down), daha önce gösterilen altyazılar arasında gezinir; böylece kaçırdığınız bir satırı yeniden dinleyebilirsiniz. Hiçbir zaman oynatmanın önüne geçip okumazlar ve Altyazıları seslendir açık da olsa kapalı da olsa çalışırlar. Windows’ta Seçenekler > Altyazı seslendirme > Uygulama sesinin konuşma hızı… ile -10 ile 10 arasında bir değer seçilebilir; 0 normal hızdır. Bu ayar oynatma hızını veya ekran okuyucu ayarlarını değiştirmez.

Oynatma > Altyazı Zamanlaması (Ctrl+Shift+T), her iki yönde en çok on dakikalık kaydırmayı 500 ms adımlarla milisaniye cinsinden ayarlar. Pozitif değerler altyazı dosyalarının gösterimini ve okunmasını geciktirir. Sıfırla sıfır değerini ayarlar; İptal önceki değeri korur. Yeni medya ayarı sıfırlar. Medya ve ekran okuyucu hızı değişmez.

Yerel kayıt oynatılırken oynatma menüsünden yüklenmiş altyazı dosyasında veya gömülü metin izinde sözcük arayabilirsiniz. Bir sonucu seçip Enter tuşuna basarak o konuma gidin. Kayıt oynatma hızını 0,75× ile 2× arasında ayarlayabilirsiniz. 1× hızına dönmek için normal hızı seçin.

Oynatma menüsünde **Altyazı dökümünü kaydet**, yüklenen metin parçasını zaman damgalarıyla dışa aktarır. Arama sonuçlarında satırları seçip **Seçili altyazıları kaydet** komutunu kullanın. Bir konuma gitmek için tek bir satır seçip Enter tuşuna basın.

### Ses çıkış cihazı {#audio-output-device}

Oynatma > Ses çıkış cihazı... (D), oynatıcının hangi hoparlörleri ya da kulaklıkları kullanacağını seçer; örneğin TV sesini ekran okuyucunuzdan uzak tutmak için. Sistem varsayılanı, Windows'un varsayılan cihazını izler. Seçim hatırlanır.


### Ekolayzer {#equalizer}

Oynatıcı penceresinde, yerleşik oynatıcının sesini şekillendirmek için Oynatma > Ekolayzer komutunu açın. Kontroller arasında Tab ile gezinin: bir Ekolayzeri etkinleştir anahtarı, bir Ön ayar seçimi (Düz, Bas artırma, Tiz artırma, Ses netliği, Klasik, Rock, Pop, Dans, Yumuşak ve Kulaklık), bir Ön yükselteç kaydırıcısı ve 60 Hz ile 16 kHz arasında on bant kaydırıcısı. Ok tuşları odaklanan kaydırıcıyı -20 ile +20 arasında bir desibel ayarlar ve her kaydırıcı bandını ve değerini duyurur. Değişiklikler hemen duyulur; bir ön ayar seçmek ekolayzeri açar, bir kaydırıcıyı taşımak ön ayarı Özel yapar. Sıfırla her kaydırıcıyı sıfıra döndürür. Tamam ayarlarınızı kaydeder; İptal ya da Escape, iletişim kutusunun açıldığı ayarları geri yükler. Ayarlarınız oturumlar arasında hatırlanır ve yerleşik oynatıcının çaldığı her kanala uygulanır. Harici oynatıcılar kendi ses ayarlarını korur, bu yüzden ekolayzer onların çaldığını değiştirmez.

### Oynatıcıyı ana pencereden yönetme {#player-from-main-window}

Ana penceredeki Oynatıcı menüsü, ona geçmeden yerleşik oynatıcıya etki eder:

- Yerleşik oynatıcıyı göster: Ctrl+Shift+J.
- Oynat/Duraklat: Ctrl+Shift+P.
- Durdur: Ctrl+Shift+S.
- Yayınla / Bağlan...: Ctrl+Shift+C.
- Ctrl+Yukarı ve Ctrl+Aşağı ses düzeyini değiştirir.

## Medya oynatıcı {#media-player}

Seçenekler > Kullanılacak medya oynatıcı, kanallarınızı neyin oynatacağını seçer: Yerleşik oynatıcı, ya da VLC, MPC, MPC-BE, MPV, PotPlayer, Kodi ya da SMPlayer gibi bir dış oynatıcı. Özel oynatıcı..., başka herhangi bir programı dosyasından seçmenize izin verir.

Kayıt, geri izleme indirmeleri ve yayınlama, hangi oynatıcıyı seçerseniz aynı çalışır. Ses parçası özellikleri ve bu kılavuzda anlatılan oynatıcı tuşları yerleşik oynatıcıya aittir.

## Tercih edilen ses parçası {#preferred-audio-track}

Seçenekler > Tercih edilen ses parçası, yerleşik oynatıcının kendiliğinden bir ses parçası seçmesini sağlar.

- "Kanalda varsa sesli betimleme parçasını tercih et", sunulduğu her yerde sesli betimlemeyi seçer. Sağlayıcıların birçok dilde gerçekten kullandığı adları tanır: audio description, AD, Audiodeskription ve Hörfilm gibi; ayrıca yayıncıların bu parçalara koyduğu işareti de tanır.
- Metin alanı parça adlarını ya da dilleri alır, en çok istenenler önce, virgülle ayrılmış; örneğin: audio description, Turkish. Boş bırakılırsa, kanalın hangi parçayla başladığıyla kalır.

Oynatıcıda elle seçilen bir parça o kanal için hatırlanır ve bir dahaki sefere bu kurallara üstünlük eder. Herhangi bir yerde en son seçilen parça, hiç seçim yapmadığınız kanallarda kullanılır.

Kayıtlar aynı seçimi izler. Yalnızca ses kaydı duyacağınız tek parçayı tutar; video kaydı tüm parçaları tutar ve onu varsayılan olarak işaretler.

## Kayıtlar {#recordings}

Kayıt kitaplığında bir veya birkaç kayıt seçip oynatma sırasına ekleyin. Sıralamayı gözden geçirmek için kuyruğu açın. Ctrl+Yukarı veya Aşağı Ok seçili kaydı taşır, Delete ise listeden kaldırır. Her kayıt baştan oynatılır. Oynatıcıdaki durdurma komutu sırayı durdurur. Geçerli kayıt bittiğinde durdurmayı da seçebilirsiniz. Dosya bulunamazsa, değişmişse veya kayıt hâlâ sürüyorsa sıra durur. **Kaydın bölümleri** altında başlığına ve başlangıç zamanına göre bir bölüm seçin ve o bölüme gitmek için Enter tuşuna basın.

Kayıt kitaplığında bir dosya seçip kayıt sorunlarının zamanlarını açın. İstediğiniz sorun üzerinde Enter tuşuna basarak yerleşik oynatıcıyı o noktadan başlatın. Tahmini zamanlar ayrıca belirtilir. Bu işlem için dosyayla eşleşen bir kayıt günlüğü gerekir.

Program, siz başka bir şey izlerken ya da hiçbir şey oynamazken herhangi bir kanalı dosyaya kaydedebilir.

- Kayıtlar > Kaydı başlat (Ctrl+Shift+R) vurgulanan kanalı kaydeder. Yeniden basıldığında durur.
- Bir kanalın menüsündeki Kaydet aynı şeyi yapar; yerleşik oynatıcıdaki Kaydet (Ctrl+R) izlediğinizi kaydeder.
- Kayıtlar > Kaydı durdur vurgulanan kanalın kaydını durdurur; Tüm kayıtları durdur hepsini durdurur.
- Kayıtlar > Kayıt klasörünü aç, dosyaların kaydedildiği klasörü açar.
- Kayıtlar > İndirme klasörünü ayarla... o klasörü seçer. Geri izleme indirmeleri de oraya gider.
- Her kayıt, kayıt klasörünün içindeki logs klasörüne bir günlük dosyası yazar. Bir kayıt uyarı ya da hatayla biterse iletisi, günlükte bulunan uyarı, hata ve ölümcül hata satırlarının bir özetini içerir. Ayrıntılar için günlüğü açın. Günlüğün sonunda bir özet bulunur: kaydın ne kadar sürmesi gerektiği, gerçekte ne kadar sürdüğü ve türlerine göre gruplanmış tüm uyarılar ve hatalar, ortaya çıktıkları zamanlarla birlikte.

Yerleşik oynatıcıda izlediğinizi kaydetmek sağlayıcıyla aynı bağlantıyı kullanır; bir kerede yalnızca bir akışa izin veren hesaplarda bile çalışır.

Kaydı durdurduğunuzda veya uygulamadan çıktığınızda dosyanın yazımını tamamlaması için süre tanınır. Bu süre dosyaya ve kayıt biçimine bağlıdır.

Kayıtlar > Kayıt alanı izleme, kayıt sırasında boş alanı beş saniyede bir denetler. Uyarı varsayılan olarak 1024 MiB altında etkindir. Otomatik durdurma başlangıçta kapalıdır; açıp başlangıçta 256 MiB olan eşiği seçerek sürücü dolmadan dosyaların düzgün kapatılmasını isteyebilirsiniz. Uyarı eşiği durdurma eşiğinden düşük olamaz. Aynı sürücüye yapılan kayıtlar için ortak bir uyarı verilir; durdurma etkinse etkilenen tüm kayıtlar durdurulur. Denetim alan ayırmaz ve dolu veya bağlantısı kesilmiş bir sürücüde dosyaların kapanacağını garanti etmez.

Kayıtlar > Kayıt Kitaplığı, geçerli kayıt klasörü dahil en fazla 20 klasördeki tamamlanmış dosyaları listeler. Klasör Ekle, mevcut bir klasörü ekler; yeni kayıtların kaydedileceği yeri değiştirmez. Klasörü Kitaplıktan Kaldır dosyalara dokunmaz. Geçerli kayıt klasörü kaldırılamaz.

Başlık, kanal veya tarihe göre arayın. Oynat / Sürdür dosyayı açar ve varsa kayıtlı konumu önerir. Süre ve tamamlanma durumu biliniyorsa gösterilir; eski dosyalarda Bilinmiyor yazabilir. Devam eden kayıtlar ve yerleşik oynatıcıda açık dosyalar listelenmez. Başlığı Yeniden Adlandır yalnızca görünen başlığı değiştirir; dosya adı, sürdürme konumu ve yer işaretleri korunur. Yenile listeyi yeniden okur.

Kayıt Çöp Kutusuna Taşı dosyayı kendi kayıt klasöründeki uygulama çöp kutusuna taşır; disk alanı boşaltmaz. Silinen Kayıtları Göster bu dosyaları listeler. Kaydı Geri Yükle, mevcut dosyaların üzerine yazmadan dosyayı özgün klasörüne döndürür. Bu görünümde Kayıt Dosyasını Sil, onaydan sonra dosyayı kalıcı olarak siler. Zamanlanmış Kayıtlar listesinden bir girdiyi kaldırmak medya dosyasını silmez.

Tüm Kayıt Klasörleri yapılandırılan klasörleri birleştirir. Duruma göre filtreleyin; tarih, başlık, süre veya boyuta göre sıralayın. Azalan sıralamayı tersine çevirir. Ctrl+A görünen tüm satırları seçer; sayı ve toplam boyut gösterilir. Çöp kutusu, kalıcı silme ve geri yükleme çoklu seçimi destekler; oynatma ve yeniden adlandırma tek kayıt gerektirir. Tarama ve filtreleme arka plandadır; kapatma onaylanmış işlemleri iptal etmez.

Kayıt Kitaplığı > Listeyi CSV Olarak Dışa Aktar komutu süzülmüş ve sıralanmış listeyi başlık, kanal, tarih, süre, durum ve boyutla kaydeder. Dosya yolları ve akış adresleri dahil edilmez; metindeki formül önekleri korunur. Kitaplık kapanırken klasörü, aramayı, durum süzgecini ve sıralamayı hatırlar. Silinmiş kayıtlar yeniden açılışta daima gizlidir. Dışa aktarma yalnızca istendiğinde yapılır ve medyayı yeniden taramaz.

Düzenleyicide **Sırayı kaydet**, kalan kayıtları sırasıyla saklar. Aynı pencereden kayıtlı sıra yüklenebilir veya silinebilir. Her dosya sırası geldiğinde denetlenir. Başarılı başlangıç ve bitişler için **Kayıt bildirimleri** bölümünde iletişim kutusu, sesli bildirim veya yalnızca geçmiş seçilebilir. Yerel bir kayıttan kesit almak için adlandırılmış bir yer imi ekleyin, Oynatma menüsünde **Kayıt kesitini kaydet** komutunu seçip sınırları belirtin. Görüntü ve ses arka planda yeni bir MKV dosyasına kaydedilir.

### Kayıt biçimi {#recording-formats}

Kayıtlar > Kayıt biçimi, kayıtların nasıl saklanacağını seçer:

- Sağlayıcı kalitesi (kopya, MKV): akış, yayımlandığı gibi, tüm ses ve altyazı parçalarıyla. Sağlayıcının gönderdiği her şeyi tutar.
- MP4 özgün videoyu kopyalar ve her ses izini 192 kbit/sn hedef bit hızıyla AAC olarak kodlar. Altyazılar ve teletekst eklenmez. MKA tüm ses izlerini özgün kodlamalarıyla kopyalar.
- x264 yeniden kodlama (MKV ya da MP4): daha küçük, yeniden kodlanmış dosya. Çok daha fazla işlemci zamanı kullanır.
- Yalnızca ses (MP3 V0, FLAC, WAV, AAC M4A ya da Opus): yalnızca ses; radyo için kullanışlı.

### Zamanlanmış kayıtlar {#scheduled-recordings}

Planlanmış kayıtlarda **Rehberdeki değişiklikleri incele** seçeneği, programı aynı kanalda ilk başlangıç saatinden altı saat öncesine ve sonrasına kadar arar. Onay vermeden önce saatleri, ek kayıt süresini ve olası çakışmaları kontrol edin. Elle girilmiş ve sabit saatte yinelenen kayıtlar saatlerini korur. Rehber güncellendiğinde bildirim almayı açabilirsiniz. Alternatif yayın araması aynı saatte başka kaynaktaki yayını da gösterir. Hesaba bir sınır atanmışsa gereken bağlantı sayısı ve bu sınır sonuçlarda görünür.

Henüz başlamamış, yinelenen bir kaydın bağlam menüsünden Yalnızca Bu Kaydı Atla seçeneğini kullanın. Onaydan sonra sonraki kaydın saati bildirilir. Kaçırılmış, başarısız veya kısmi bir kaydı, program kanal arşivinde durduğu ve boş bir kayıt bağlantısı bulunduğu sürece ayrı bir dosyaya indirebilirsiniz.

Gelecek bir programı kaydetmek için EPG'yi görüntüle..., Şimdi yayında ya da arama sonuçlarındaki bir program satırında bir program üzerinde Kayıt zamanla'yı seçin. Bir kanalda Kayıt zamanla, önce programı seçebilmeniz için onun rehberini açar.

Kayıtlar > Zamanlanmış kayıtlar... her zamanlanmış, süren ve bitmiş kaydı zamanı, başlığı, kanalı, durumu ve biçimiyle listeler.

- Bir kayıtta Uygulamalar tuşu ya da Shift+F10 menüsünü açar: Yenile, İptal ve Sil.
- View EPG ve Şimdi yayında içindeki program menülerinde Kayıt zamanla yanında Her gün kaydet, Her hafta kaydet ve Diziyi kaydet bulunur. Uygulama çalışırken dizi kuralı, o kanalda aynı başlıkla yayımlanacak programları arar. Zaten zamanlanmış, kaydedilmekte olan veya başarıyla kaydedilmiş bölüm yeniden zamanlanmaz; tekrarlar bölüm numarası, başlığı veya açıklamasıyla tanınır.
- Birden fazla kayıt seçilebilir; Ctrl+A tüm satırları seçer.
- Delete ya da sayısal tuş takımındaki Delete onay ister, ardından seçili kayıtları kaldırır. Seçili kayıtlardan süren varsa program önce onları durdurur.
- Escape pencereyi kapatır.

Zamanlanmış kayıtlar, program çalışırken kendi kendine başlar; sistem tepsisine küçültülmüşken bile. Pencere, açtığınızda ve bir kayıt her başladığında, bittiğinde ya da iptal edildiğinde kendiliğinden yenilenir; bu yüzden Yenile komutuna nadiren gerek olur.

Kayıtlar > Kayıt Bağlantısı Sınırları her sağlayıcı hesabı için kayıtlara 1–64 bağlantı ayırır; 0 ek sınır koymaz. Oynatmayı ve diğer cihazları hesaba katın; bu ayar sağlayıcının gerçek sınırını öğrenmez. Zamanlama sırasında aynı tanımlanmış hesaptaki kayıtların en yüksek eşzamanlı bağlantı sayısı denetlenir. Sınırın aşılması onay gerektirir; bilinen sınır yoksa olağan çakışma uyarısı gösterilir. Ayrılan bağlantılar doluysa yeni kayıt reddedilir, mevcut kayıtlar devam eder. Oynatıcının yerel arabelleğinden yapılan kayıt ek sağlayıcı bağlantısı sayılmaz. Tek akışlı hesaplar için mevcut korumalar geçerliliğini korur.

Başlamayı bekleyen zamanlanmış kayıtlar varken program kapanmadan önce sorar, çünkü bu kayıtlar yalnızca program çalışırken başlayabilir. Yine de kapatırsanız bekleyen kayıtlar başlamaz.

Boş olmayan bir dosya tek başına kaydın başarılı olduğunu göstermez. Kesintiye uğrayan kayıtlar Kısmi olarak işaretlenir ve oluşturulan dosyalar korunur; kasıtlı durdurma Kullanıcı tarafından durduruldu olarak gösterilir. Başarısız, kaçırılmış veya kısmi bölümler, aynı yayın tekrar tekrar denenmeden sonraki bir yayından zamanlanabilir. Liste yenilendiğinde çoklu seçim korunur ve listenin yalnızca bir bölümü seçilmiş olsa bile kaldırma onayı etkilenen öğe sayısını belirtir.

İptal, silme veya yineleme değişikliği kaydedilemezse önceki zamanlama korunur ve hata gösterilir. Okunamayan zamanlama dosyası, yeni kayıtlar kaydedilmeden önce ayrı olarak yedeklenir. Yedekleme de başarısız olursa özgün dosyayı korumak için değişiklikler engellenir. Yeniden başlatmadan önce disk alanını ve izinleri kontrol edin.

Windows'ta Kayıtlar > Kayıt Sırasında Otomatik Uykuyu Önle varsayılan olarak açıktır. Kayıt boyunca Windows'un uyanık kalmasını ister. Ekranı açık tutmaz; dizüstü bilgisayarın kapağını kapatmak gibi kullanıcının başlattığı uykuyu engellemez.

Zamanlanmış Kayıtlar İçin Uyandır (Windows) varsayılan olarak kapalıdır. Açıldığında, başlangıç öncesi ek süre dahil sonraki kaydın başlangıcından 60 saniye önce uyandırma zamanlayıcısı ister. Uygulama açık kalmalı, donanım ve Windows güç ayarları uyandırma zamanlayıcılarını desteklemelidir. Kapatılmış bir bilgisayarı açamaz. Zamanlama değişiklikleri ve iptaller zamanlayıcıyı günceller; uygulamadan çıkmak kaldırır.

Zamanlanmış Kayıtlar içindeki Kayıt Çakışmaları, seçilen kaydın zaman payları dahil çakışmalarını listeler. Ayrıntılarda kanal, hesap takma adı ve gerçek kayıt aralığı bulunur. Zamanları Düzenle mevcut düzenleyiciyi açar. Onay penceresi bu ayrıntıları ve Yine de Zamanla seçeneğini sunar. Bilinen bütçe aynı hesabı karşılaştırır; yoksa sağlayıcı sınırı iddiası olmadan zaman çakışmaları gösterilir.

Zamana Göre Planla penceresinde tekrar günlerini seçin veya dizi kuralı olmayan tek bir bekleyen kayıt için Planlanmış Kayıtlar > Seçilen Günlerde Tekrarla komutunu kullanın. Gün seçilmezse kayıt bir kez yapılır. Yeni kaydın ilk başlangıcı seçilen bir güne denk gelmelidir. Sonraki kayıtlar gece yarısını aşan aralıklar ve paylar dahil yerel program saatlerini korur; saat değişiminde var olmayan aralıklar atlanır. Uygulama açık kalmalıdır. Bağlantı sınırları geçerliliğini korur.

Planlanmış kaydın bağlam menüsünden veya çakışma penceresinden Başka bir yayın saati bul komutunu seçin. Arama önümüzdeki 14 günü kapsar. Bölüm numarası eşleşirse aynı bölüm, yalnızca başlık eşleşirse olası tekrar olarak gösterilir. Onaylamadan önce saati ve çakışmaları kontrol edin. Diğer kayıtların saatleri korunur.

Zamanlanmış kayıtların bağlam menüsünde yinelenen bir kayıt veya dizi kuralını belirli tarihler arasında duraklatabilirsiniz. İlk ve son gün araya dahildir. Kayıt sonraki uygun yayında sürer. Arayı daha erken de kaldırabilirsiniz. Birden fazla yaklaşan kaydı seçerek baştaki ve sondaki ek sürelerle birlikte tek bir .ics dosyasına aktarabilirsiniz. Normal çıkışta uygulama süren kaydı durdurmadan önce onay ister ve dosyaları yazmayı tamamlar. Onaylamadan önce, saatleri biliniyorsa atlanacak ilk kaydı ve aradan sonraki ilk kaydı görebilirsiniz.

Zamanlanmış Kayıtlar’da başlığa veya kanala göre filtrelemek için Ctrl+F tuşlarına basın. Gelecek yedi günü, başarısız ve kısmi kayıtları veya duraklatılan kuralları seçin. Tam liste için aramayı temizleyip Tümü’nü seçin.

### Zamanlama payı {#schedule-padding}

Programlar nadiren tam zamanında başlar ve biter. Kayıtlar > Zamanlama payı..., zamanlanmış bir kaydın bir programdan kaç dakika önce başlayacağını ve bitiminden kaç dakika sonra kaydetmeye devam edeceğini ayarlar. Elle yapılan kayıtlar etkilenmez. Geri izleme indirmeleri de aynı dakikaları kullanır: sağlayıcı sunabildiği sürece sağlayıcıdan istenen arşiv aralığı bu dakikalar kadar genişletilir ve dosya programdan kısa gelirse indirme yeniden denenir.

Bekleyen bir kaydın bağlam menüsünde Bu kaydın ön ve son ek süreleri komutunu seçin. Programın özgün saatleri korunur. Yinelenen kayıtlarda değişikliği sonraki kayıtlara da uygulayabilirsiniz.

### Kayıtlardan sonra kapatma {#shutdown-after-recordings}

Kayıtlar > Kayıtlar bittiğinde bilgisayarı kapat, her süren ve zamanlanmış kayıt bittiğinde bilgisayarı kapatır; gece yarısı kaydı için kullanışlıdır.

Hâlâ bir şey kaydediyorken ya da programda beklerken hiçbir zaman devreye girmez. Zamanı gelince bir pencere 60 saniye geriye sayar; odak Kapatmayı iptal et üzerindedir, Enter ya da Escape onu durdurur, Şimdi kapat beklemez. Seçenek, bir kez kullanıldıktan ya da iptal edildikten sonra kendiliğinden kapanır.

## Yayınlama {#casting}

Yayınlama, bir kanalı ağınızda bir TV'ye ya da hoparlöre gönderir: Chromecast ve diğer Google Cast cihazları, AirPlay hoparlörleri, DLNA ve UPnP işleyicileri, Sonos hoparlörleri, Roku oynatıcıları ve Kodi.

Dosya > Şuraya yayınla... ağınızı tarar ve bulduğu cihazları, her birinin ardından türüyle listeler. Bir cihaz ve Bağlan'ı seçin. Bağlandıktan sonra bir kanal oynatmak onu cihaza gönderir. AirPlay ve Sonos gibi hoparlörler kanalın sesini çalar. Yeniden Şuraya yayınla... seçmek bağlantıyı keser.

Yerleşik oynatıcıdaki Yayınla düğmesi, Oynatıcı > Yayınla / Bağlan... (Ctrl+Shift+C) ve oynatıcıda Ctrl+C aynı şeyi yapar.

Yayınlamak için bilgisayar ve cihaz aynı ağda olmalıdır.

## Hesap bilgileri {#account-info}

Dosya > Hesap bilgileri (Ctrl+Shift+A) Xtream Codes ve Stalker Portal hesaplarınızın durumunu gösterir: hesabın etkin olup olmadığı, bitiş tarihi ve kalan günler, deneme olup olmadığı, kaç bağlantıya izin verdiği ve kaçının açık olduğu. Oynatma listesi adreslerinde bulunan hesaplar da listelenir.

Listedeki bir hesabı seçin; ayrıntıları aşağıdaki salt okunur alanda görünür. Yenile sağlayıcıya yeniden sorar; Ayrıntıları kopyala ayrıntıları panoya koyar. Şifreler asla gösterilmez.

## Seçenekler {#options}

Seçenekler menüsü programın ayarlarını tutar. Her biri değiştirdiğiniz anda kaydedilir.

- Kullanılacak medya oynatıcı: bkz. Medya oynatıcı.
- Tercih edilen ses parçası: bkz. Tercih edilen ses parçası.
- Dil: bkz. Dil.
- Sistem tepsisine küçült: bkz. Sistem tepsisi.
- Enter'a basıldığında oynatıcıyı göster: açıkken, kanal oynatmak yerleşik oynatıcı penceresini gösterir. Kapalıyken, oynatma başlar ve odak kanal listesinde kalır.
- Yayın URL'sini göster: ana pencerede bölüm açıklamasından sonra Yayın URL'si alanını ekler.
- Güncellemeleri otomatik denetle: bkz. Güncellemeler.
- Otomatik Duyurular: Otomatik oynatıcı ve kanal geri bildirimi için Hiçbiri, Yalnızca hatalar, Önemli olaylar veya Ayrıntılı durum seçeneğini seçin. Aynı menü üç tür duyuruyu ayrı ayrı açar veya kapatır: Oynatma, Altyazılar ve Rehber.
- Klavye Kısayolları: komutun tuş kombinasyonunu değiştirin. Çakışan kısayollar reddedilir; kaydettikten sonra programı yeniden başlatın.
- Ayarları Dışa Aktarma ve Ayarları İçe Aktarma: çalma listelerinin, rehber kaynaklarının, favorilerin ve tercihlerin şifrelenmiş bir yedeğini kaydedin veya geri yükleyin. Yedekleme şifresini saklayın; sağlayıcı kimlik bilgilerini geri yüklemek için buna ihtiyacınız var. İçe aktarma önce geçerli ayarlarınızın doğrulanmış şifreli kurtarma kopyasını oluşturduğunuz yeni bir parolayla açıklayıp kaydeder, ardından içe aktarılacak yedeğin mevcut parolasını sorar; iptal etmek ayarlarınızı değiştirmez.
- Oynatma ve yenileme ayarları: oynatıcının arabelleği, en yüksek yayın kalitesi, oynatma listelerinin (varsayılan olarak üç saatte bir) ve program rehberinin ne sıklıkta yenileneceği ve program başladığında son izlenen kanalın oynatılıp oynatılmayacağı.

### Dil {#language}

Seçenekler > Dil, programın dilini seçer. Otomatik, Windows'unuzu ya da masaüstünüzün dilini izler ve çevirisi yoksa İngilizce'yi kullanır. Değişiklik, programı yeniden başlattıktan sonra tam uygulanır.

Program; İngilizce, İspanyolca, Arapça, Brezilya Portekizcesi, Fransızca, Almanca, Rusça, Türkçe, İtalyanca, Lehçe, Hintçe, Basitleştirilmiş Çince, Japonca, Macarca ve Ukraynaca kullanılabilir. Düzeltmeler ve yeni diller memnuniyetle karşılanır; bkz. Yardım alma.

### Sistem tepsisi {#system-tray}

Seçenekler > Sistem tepsisine küçült açıkken, ana pencereyi kapatmak ya da küçültmek programdan çıkmak yerine onu bildirim alanında gizler; böylece zamanlanmış kayıtlar sürer. Pencereyi geri getirmek için tepsi simgesini etkinleştirin. Menüsünde ayrıca Geri yükle, Oynatıcı denetimleri, bir şey kaydedilirken Kaydı durdur, ve Çıkış vardır. Çıkış, pencereyi kapatmakla aynı onayı kullanır: bekleyen her kayıt zamanlanmış yerel saatiyle birlikte belirtilir, böylece kaydı yanlışlıkla atlamak yerine çıkışı iptal edebilirsiniz.

Programdan tümüyle çıkmak için Dosya > Çıkış (Ctrl+Q) kullanın.

## Güncellemeler {#updates}

Windows'ta program kendini güncelleyebilir. Yardım > Güncellemeleri denetle... şimdi yeni bir sürüm arar; Seçenekler > Güncellemeleri otomatik denetle zaman zaman arka planda denetler.

Bir güncelleme olduğunda size nelerin yeni olduğu söylenir ve kurmak isteyip istemediğiniz sorulur. İndirilen dosya, hiçbir şey kurulmadan önce denetlenir. Bundan sonra tek bir güncelleme penceresi işlem boyunca ekranda kalır: her adımda ne olduğunu söyler, indirme sırasında İptal düğmesi sunar, uygulama kapanıp güncelleme kurulurken ekranda kalmayı sürdürür ve yeni sürüm başladığında size bildirir. Ayarlarınız, sık kullanılanlarınız ve kayıtlarınız korunur.

Linux'ta, yeni paketi eskinin üzerine kurun.

Yardım > Yenilikler, her sürümdeki değişiklikleri en yeniden başlayarak listeler. Bölüm başlıkları her zaman sizin dilinizdedir. En yeni üç sürümün notları çevrildikten sonra sizin dilinizde gösterilir; bu, sürümden biraz sonra olabilir. O zamana kadar ve daha eski sürümler için notlar İngilizcedir.

## Sorun giderme {#troubleshooting}

- Yardım > Günlük klasörünü aç, programın günlük dosyalarının klasörünü açar; rehber içe aktarmalarının günlüğü ve kayıt başına bir günlük dahil.
- Yardım > Günlüğü ve hata ayıklama bilgilerini kopyala, programın sürümünü, sisteminizi ve güncel günlük satırlarını içeren bir raporu panoya kopyalar; hata raporuna yapıştırmaya hazır. Akış adreslerinizi içerir; sağlayıcı girişinizi barındırabilir. Herkese açık paylaşmadan önce gözden geçirin.

Sık sorunlar:

- Bir kanal oynatmıyor: birçok sağlayıcı hesap başına bir kerede yalnızca bir akışa izin verir. Aynı hesabın diğer oynatmasını, kaydını ya da indirmesini durdurun ve yeniden deneyin.
- Bir kanalın rehberi yok: EPG kaynaklarınızdan birinin onu kapsadığını denetleyin ve rehberi yeniden içe aktarın.
- Oynatma takılıyor: yerleşik oynatıcı arabelleğini kendisi ayarlar. Daha sabırlı bir arabellek için iptvclient.conf içindeki internal_player_buffer_seconds ve internal_player_max_buffer_seconds değerlerini yükseltebilirsiniz.
- Geri izleme programın kullanılabilir olmadığını söylüyor: büyük olasılıkla sağlayıcınızın arşivinden daha eski.

## Klavye kısayolları {#keyboard-shortcuts}

Her yerde:

- F1: kullandığınız şeyle ilgili yardım.

Ana pencere:

- Ctrl+M: Oynatma listesi yöneticisi.
- Ctrl+E: EPG Yöneticisi.
- Ctrl+I: EPG'yi veritabanına aktar.
- Ctrl+W: Şimdi yayında.
- Ctrl+Shift+A: Hesap bilgileri.
- Ctrl+D: seçili kanalı sık kullanılanlara ekleme, ya da kaldırma.
- Delete: seçili kanalı sık kullanılanlardan kaldırma; Sık kullanılanlar kategorisinde.
- Ctrl+Shift+R: seçili kanalın kaydını başlatma ya da durdurma.
- Ctrl+Shift+D: geri izleme indirme pencerelerini gösterme.
- Ctrl+Shift+J: yerleşik oynatıcıyı gösterme.
- Ctrl+0: önceki kanala dönme. Ctrl+H: yakın zamanda izlenen bir kanalı seçin. Ctrl+G: bir kanal numarası girin.
- Ctrl+Page Down ve Ctrl+Page Up: listedeki sonraki ve önceki kanal.
- Ctrl+Shift+I: Kayıt durumu da dahil olmak üzere şimdi ve sonraki oynatılanları duyurun.
- Ctrl+Shift+P: yerleşik oynatıcıyı oynatma ya da duraklatma.
- Ctrl+Shift+S: yerleşik oynatıcıyı durdurma.
- Ctrl+Shift+C: yayınlama ya da bağlanma.
- Ctrl+Yukarı ve Ctrl+Aşağı: yerleşik oynatıcının ses düzeyi.
- Enter: seçili kanalı oynatma.
- Uygulamalar tuşu ya da Shift+F10: kanalın menüsü.
- Ctrl+Q: çıkış.

Yerleşik oynatıcı:

- Boşluk: odaklı düğmeye basmak; örneğin Duraklat.
- Ctrl+P: oynatma ya da duraklatma.
- Ctrl+S: durdurma.
- Ctrl+R: kaydetme.
- S: Altyazı parçaları arasında geçiş yapın. I: Neyin oynandığını duyurun. Shift+S: altyazıları seslendir. C: geçerli altyazıyı okur. Page Up ve Page Down: önceki ve sonraki altyazılar.
- N ve P: sonraki ve önceki kanal. Shift+I: yayın bilgileri.
- Yukarı ve Aşağı: ses düzeyi %2 adımlarla; Ctrl ile %5 adımlarla.
- A: sonraki ses parçası.
- D: ses çıkış cihazı.
- Ctrl+C: yayınlama.
- F11: tam ekran; Escape tam ekrandan çıkar.
- Ctrl+W: oynatıcıyı gizleme.
- Ctrl+Q: oynatıcıyı kapatma.

Oynatma listesi yöneticisi ve EPG Yöneticisi'ndeki kaynak listeleri:

- F2: yeniden adlandırma.
- Delete: silme.
- Ctrl+E: düzenle.

## Yardım alma {#support}

Sorular, hata raporları ve sürüm haberleri:

- SerrebiProjects Telegram grubu: https://t.me/SerrebiProjects
- GitHub'da hata raporları ve öneriler: https://github.com/serrebidev/Accessible-IPTV-Client/issues

Yardım > Hakkında..., kullandığınız sürümü gösterir ve ikisine de bağlantı verir. Sorun bildirirken Yardım > Günlüğü ve hata ayıklama bilgilerini kopyala, izlenmesi için gereken ayrıntıları verir. Yardım > GitHub'da sorun bildir bir başlık ve açıklama ister, ardından GitHub'ın yeni sorun sayfasını ikisi ve sürümünüz doldurulmuş olarak açar; oturum açın ve “Create” düğmesine basın.

Tarayıcı bildirimi açamazsa yeniden deneyebilir veya bildirimi kopyalayarak başlığı ve açıklamayı saklayabilirsiniz.

## Kişisel araçlar {#personal-tools}

Adlandırılmış bir sık kullanılanlar listesinde kullanılamayan kanalı seçip Kullanılamayan Kanalı Yeniden Eşleştir komutunu kullanın. Yerine kullanacağınız kanalı arayıp seçimi onaylayın. Kanalın listedeki yeri korunur.

Zamanlanmış kayıtlar, hatırlatıcılar ve kayıtlı arama bildirimleri için uygulamayı açık tutun. Hatırlatıcılar ve arama bildirimleri uyuyan bilgisayarı uyandırmaz. Zamanlanmış Kayıtlar bölümündeki seçenek açıksa kayıtlar Windows'ta uyandırma zamanlayıcısı isteyebilir.

- Kayıtlar > Saate Göre Planla rehber olmadan çalışır. Yerel saati YYYY-AA-GG SS:DD olarak girin; saat değişikliğinde doğru zamanı seçin. Saatleri Düzenle bekleyen kaydı veya süren kaydın bitişini değiştirir. Bağlantı çakışmalarını Zamanlanmış Kayıtlar bölümüne göre onaylayın; süre en fazla yedi gündür.
- İsteğe bağlı oynatmada Ctrl+Left/Right 10 saniye, Ctrl+Shift+Left/Right 60 saniye atlar. Ctrl+T zaman seçimini açar, T geçen, toplam ve kalan süreyi okur. Kısayollar değiştirilebilir. Akış konum değiştirmeyi desteklemeli ve süresi bilinmelidir; canlı yayın değişmez.
- Görünüm > Favori Listeleri, mevcut favorilerden ayrı olarak her biri 2000 kanallı en fazla 50 adlı listeyi yönetir. Eklemek için pencereyi açmadan önce kanalı seçin. Yukarı/Aşağı Taşı veya Ctrl+Up/Down sıralamayı değiştirir. Eksik kanallar listede kalır ancak yeniden kullanılabilir olana kadar oynatılamaz.
- Görünüm > Kayıtlı Program Aramaları tüm kanallarda, seçili kanalda veya bir favori listesinin o anki kanallarında başlık ya da açıklama arayan en fazla 30 arama saklar. Rehber içe aktarıldıktan sonra ve her 15 dakikada bir gelecek 14 gün aranır. Arama başına en fazla 500 sonuç gösterilir; kesilen aramaları daraltın. Yeni sonuçlar duyuru ayarlarına göre bildirilir. Sonuçlardan hatırlatıcı veya kayıt oluşturabilirsiniz.
- Şifreli dışa aktarma, medya dosyaları hariç kayıt planlarını, hatırlatıcıları ve arama geçmişini de içerir. İçe aktarma değişecek öğe sayılarını gösterir ve uygulamayı kapatır; bitirmek için yeniden açın. Önce kayıtları ve indirmeleri bitirin. Geçmiş veya önceden başlamış kayıtlar yeniden başlamaz. Eski yedekler yalnızca ayarları değiştirir, yerel planları ve hatırlatıcıları korur. İçe aktarmadan önce geçerli ayarlarınızın doğrulanmış şifreli kurtarma kopyası kendi yeni parolasıyla kaydedilir; ancak o zaman yedeği seçip mevcut parolasını girersiniz. Boş veya uyuşmayan parolalar düzeltip yeniden denenebilir ya da ayarlarınız değiştirilmeden iptal edilebilir.

Görünüm > Bildirim Geçmişi, geçerli oturumda kuyruğa alınan son 200 bildirimi tutar. Ayrıntıları okumak için bir girdi seçin; Yenile listeyi günceller, Ayrıntıları Kopyala metni kopyalar. URL'lerde ve kimlik doğrulama satırlarında tanınabilen giriş bilgileri geçmişte ve kopyalanan metinde gizlenir. Bu, herhangi bir iletinin özel bilgi içermediğini garanti etmez. Geçmişi Temizle onay ister. Uygulama kapanınca geçmiş silinir; mevcut günlük dosyaları değişmez.

Hatırlatma ve arama geçmişi yazımları, yedek şifreleme ve dosya işlemleri arka planda çalışır. Başarısız yazımlarda önceki veriler korunur. Geçersiz durumlu girdiler özgün dosya korunduktan sonra atlanır; koruma başarısızsa değişiklikler engellenir. Kayıt dizininin okuma ve yazma boyut sınırı aynıdır; fazla büyük bir yenisi öncekinin üzerine yazmaz.
