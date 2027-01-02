<!--
Guide de l'utilisateur d'Accessible IPTV Client, en français. La référence
anglaise se trouve dans docs/help/en.md. Note aux traducteurs : conserver les
identifiants {#topic ID} tels quels ; ne traduire que le texte du titre. Une
section pas encore traduite peut simplement être omise ; F1 ouvrira alors la
section anglaise.
-->

# Guide de l'utilisateur d'Accessible IPTV Client {#user-guide}

Accessible IPTV Client lit la télévision en direct, la radio et la vidéo à la demande de fournisseurs IPTV. Il est conçu pour le clavier et pour les lecteurs d'écran tels que NVDA, JAWS, Narrator et Orca, et il gère des listes de lecture et des guides de programmes très volumineux.

Ce guide explique chaque partie du programme. Appuyez sur F1 n'importe où dans le programme pour l'ouvrir à la section sur ce que vous utilisez à ce moment-là.

## Utiliser ce guide {#using-help}

La fenêtre du guide comporte quatre parties, dans l'ordre de tabulation :

- Rubriques : la liste des sections. S'y déplacer avec les flèches déplace le texte du guide vers cette section. Appuyez sur Entrée pour entrer directement dans le texte.
- Texte du guide : tout le guide en un seul document en lecture seule. Lisez-le avec les flèches ou avec la commande de lecture continue de votre lecteur d'écran ; sélectionner et copier du texte fonctionne comme dans n'importe quel document.
- Rechercher : tapez un mot et appuyez sur Entrée pour sauter à l'endroit suivant où il apparaît.
- Fermer.

Touches dans la fenêtre du guide :

- Ctrl+F : aller au champ Rechercher.
- F3 : trouver l'occurrence suivante. Shift+F3 : trouver l'occurrence précédente.
- F1 : revenir à cette section.
- Échap : fermer le guide et revenir à l'endroit d'où vous venez.

F1 est contextuel. Appuyé sur un élément de menu, dans une boîte de dialogue, dans le lecteur intégré ou sur un contrôle de la fenêtre principale, il ouvre le guide à la section sur cet élément. Là où aucune section n'a encore été écrite, le guide s'ouvre à son début. Aide > Guide de l'utilisateur l'ouvre toujours au début.

Le guide fait partie du programme ; il fonctionne donc sans connexion Internet. Il s'affiche dans la langue de l'interface du programme lorsqu'une traduction existe, sinon en anglais.

## Premiers pas {#getting-started}

1. Ouvrez Fichier > Gestionnaire de listes de lecture (Ctrl+M) et ajoutez votre fournisseur : un fichier ou une adresse de liste M3U, un compte Xtream Codes, ou un compte Stalker Portal. Choisissez OK. Les chaînes se chargent en arrière-plan.
2. Si votre fournisseur vous donne une adresse de guide de programmes (EPG), ajoutez-la dans Fichier > Gestionnaire EPG (Ctrl+E). Les comptes Xtream Codes peuvent l'ajouter pour vous.
3. Importez le guide avec Fichier > Importer l'EPG dans la base de données (Ctrl+I). Cela s'exécute en arrière-plan et vous prévient une fois terminé.
4. Choisissez une catégorie, choisissez une chaîne et appuyez sur Entrée pour la lire.

Vos listes de lecture, sources de guide et réglages sont conservés entre les sessions ; il ne faut donc le faire qu'une seule fois.

## La fenêtre principale {#main-window}

La fenêtre principale est l'endroit où vous parcourez les chaînes et les lisez. Tab parcourt ses contrôles dans cet ordre, et Shift+Tab revient en arrière :

1. Vue de la liste de lecture : quelle liste parcourir.
2. Catégories : les groupes de chaînes.
3. Rechercher : filtre la liste des chaînes.
4. Chaînes : les chaînes de la catégorie choisie, ou les résultats de recherche.
5. Description de l'épisode : ce qui passe maintenant sur la chaîne surlignée.
6. URL du flux : l'adresse de la chaîne surlignée, affichée uniquement si Options > Afficher l'URL du flux est activé.

Après le dernier contrôle, Tab revient au premier.

Sous Linux, les menus que décrit ce guide se trouvent sous le bouton Menu en haut de la fenêtre.

### Vue de la liste de lecture {#playlist-view}

Quand vous avez plusieurs listes de lecture, la liste Vue de la liste de lecture choisit ce que les catégories et les chaînes affichent : toutes les listes, ou une seule. Votre choix est mémorisé.

### Catégories {#categories}

La liste des catégories contient les groupes de chaînes de vos listes. Ses premières lignes sont Toutes les chaînes puis, une fois que vous en avez ajouté, Favoris. Chaque ligne indique combien de chaînes elle contient.

- Les flèches haut et bas parcourent les catégories sans changer la liste des chaînes, pour que vous puissiez d'abord les écouter.
- Entrée ouvre la catégorie surlignée et passe à la liste des chaînes.
- Tab ouvre la catégorie surlignée et passe au champ Rechercher.
- Les flèches gauche et droite replient et déplient une catégorie qui a des sous-groupes.

Sur une catégorie, la touche Applications ou Shift+F10 propose Masquer et Choisir les catégories. Une catégorie masquée n'apparaît plus dans la liste des catégories, dans Toutes les chaînes ni dans les recherches ; ses chaînes favorites restent dans Favoris. Affichage > Choisir les catégories présente toutes les catégories avec une case à cocher, pour en masquer ou en afficher beaucoup à la fois. Les chaînes en direct et la vidéo à la demande ont chacune leur propre liste.

### Recherche {#search}

Saisissez tout ou partie du nom de la chaîne, puis appuyez sur Entrée ou Tab. Effacez le champ et appuyez sur Entrée pour retrouver toute la catégorie. Pour rechercher par titre une émission en cours, appuyez sur Ctrl+W et utilisez le filtre.

### La liste des chaînes {#channel-list}

La liste des chaînes affiche les chaînes de la catégorie ou de la recherche choisie.

- Entrée lit la chaîne surlignée.
- La touche Applications, Shift+F10 ou un clic droit ouvre le menu de la chaîne : Lire, Ajouter aux favoris ou Retirer des favoris, Enregistrer ou Arrêter l'enregistrement, Programmer l'enregistrement, Afficher l'EPG…, et Rattrapage pour les chaînes qui ont une archive.
- Ctrl+D ajoute la chaîne aux favoris ou la retire. Dans la catégorie Favoris, Suppr la retire.
- Ctrl+Shift+R démarre l'enregistrement de la chaîne ; appuyé de nouveau, il l'arrête.
- Ctrl+G demande un numéro de chaîne et lit la chaîne correspondante. Ctrl+0 revient à la chaîne précédente et Ctrl+H ouvre Récemment regardé.
- Ctrl+Shift+I annonce la chaîne actuelle, les horaires des programmes, le prochain programme et l'état d'enregistrement sans déplacer le focus.

Les chaînes favorites sont marquées « (Favori) », et chaque ligne nomme aussi l'émission à l'antenne quand le guide la connaît. Quand une recherche a aussi trouvé des émissions, ses lignes nomment l'émission et la chaîne qui la diffuse.

Ctrl+Page suivante et Ctrl+Page précédente lisent la chaîne suivante et la chaîne précédente de la liste affichée. Affichage > Trier les chaînes classe la liste selon l'ordre de la liste de lecture, le nom ou le numéro de chaîne, ou place d'abord les films et séries les plus récents.

### Description de l'épisode et URL du flux {#episode-description}

Tab depuis la liste des chaînes atteint la Description de l'épisode : l'émission à l'antenne sur la chaîne surlignée, avec ses horaires et sa description, et ce qui vient ensuite. Shift+Tab revient directement à la liste des chaînes. Le texte suit la chaîne surlignée.

Quand Options > Afficher l'URL du flux est activé, le champ URL du flux arrive un Tab plus loin. Il montre l'adresse de la chaîne, utile pour signaler un problème. La plupart des gens le laissent désactivé.

## Favoris {#favorites}

Les favoris gardent au même endroit les chaînes que vous regardez le plus. Appuyez sur Ctrl+D sur une chaîne, utilisez son menu, ou Affichage > Ajouter aux favoris. Les favoris apparaissent dans la catégorie Favoris près du haut de la liste des catégories, et Affichage > Aller aux favoris vous y conduit.

Pour retirer un favori, appuyez de nouveau sur Ctrl+D dessus, ou sur Suppr dans la catégorie Favoris.

Les favoris sont stockés par fournisseur et chaîne, pas par adresse de flux ; ils survivent donc à une actualisation de la liste. Rien sur votre compte n'est stocké avec eux.

Affichage > Récemment regardés répertorie les chaînes que vous avez écoutées. Affichage > Chaîne précédente (Ctrl+0) revient à la chaîne que vous avez regardée avant celle-ci.

Dans les listes de favoris, exportez une seule liste en conservant son ordre, sans adresse de flux ni identifiants. Importez-la sur l’autre ordinateur sous un nouveau nom. Vérifiez les correspondances et choisissez une chaîne locale en cas d’ambiguïté. Les entrées non associées gardent leur place et peuvent être rattachées plus tard.

## Vidéo à la demande {#video-on-demand}

Affichage > Vidéo à la demande (films && séries) bascule la liste des catégories des chaînes en direct vers les films et séries de votre fournisseur. Les catégories s'appellent Movies ou Series suivis de la catégorie du fournisseur. Choisir une série liste ses épisodes dans l'ordre des saisons et des épisodes. Appuyez sur Entrée pour lire un film ou un épisode.

Affichage > TV en direct && Rattrapage revient aux chaînes en direct. Le champ de recherche se vide au changement.

La vidéo à la demande fonctionne mieux avec les comptes Xtream Codes, qui décrivent correctement leur catalogue. Pour les simples listes M3U, le programme reconnaît les films et les séries d'après leurs noms de groupe et leur numérotation d'épisodes.

Lecteur > Lire automatiquement l’épisode suivant est désactivé par défaut. S’il est activé, un épisode terminé normalement déclenche un compte à rebours de dix secondes avant l’épisode suivant identifié. Lire maintenant démarre immédiatement ; Annuler ou Échap empêche la suite. Un arrêt manuel ou une erreur prématurée ne la déclenche pas. Changer de lecture ou de liste invalide une continuation devenue obsolète ; sans épisode suivant identifié sans ambiguïté, la lecture s’arrête.

Lecture > Épisode précédent (Ctrl+Page précédente) et Épisode suivant (Ctrl+Page suivante) permettent de changer d’épisode dans la série actuelle. Les raccourcis sont configurables. La lecture continue pendant la recherche. Un épisode indisponible ou ambigu ne provoque aucun changement. Une nouvelle lecture ou un changement de liste invalide la recherche précédente.

Continuer à regarder propose un choix de type : vidéo à la demande ou enregistrements. Les positions locales restent séparées. Leur vérification recherche en arrière-plan dans les seuls dossiers configurés et exige un chemin et des caractéristiques de fichier identiques. Les fichiers absents ou remplacés ne sont pas lus. La suppression des positions concerne seulement le type sélectionné.

Tous les films et séries, en haut de la liste des catégories, contient tout le catalogue : une recherche y couvre donc toutes les catégories. Ctrl+D ajoute un film ou une série aux Favoris, qui apparaissent alors comme une catégorie. Sur un titre, la touche Applications propose aussi Télécharger, qui enregistre le film ou l'épisode avec vos enregistrements, et Détails, qui lit l'intrigue, la distribution, le genre et la note lorsque le fournisseur les a.

## Gestionnaire de listes de lecture {#playlist-manager}

Fichier > Gestionnaire de listes de lecture (Ctrl+M) liste vos sources de listes de lecture. Il s'ouvre avec le focus sur la liste.

- Ajouter un fichier : une liste M3U ou M3U8 sur votre ordinateur.
- Ajouter une URL : l'adresse Internet d'une liste M3U.
- Ajouter Xtream Codes : un compte Xtream Codes.
- Ajouter un Stalker Portal : un compte portail Stalker (MAG).

Sur une source de la liste, la touche Applications ou Shift+F10 ouvre son menu : Copier l'URL, Renommer (F2) et Supprimer (Suppr). Un nom que vous donnez à une source n'est qu'une étiquette ; il ne change pas la source.

Actualiser (F5), dans le même menu, télécharge à nouveau cette liste et recharge les chaînes, puis annonce la fin. Une nouvelle liste doit d'abord être enregistrée avec OK. Les listes sont aussi actualisées à chaque démarrage du programme et toutes les trois heures. Seule la liste en surbrillance est actualisée ; les autres gardent leurs chaînes. Pour actualiser toutes les listes, appuyez d'abord sur Ctrl+A dans la liste.

Choisissez OK pour conserver vos modifications, ou Annuler pour les abandonner. Les chaînes se rechargent après OK.

Modifier (Ctrl+E), dans le même menu, change l'adresse d'une source ou les informations d'un compte. Un compte modifié garde ses favoris et ses catégories masquées.

### Comptes Xtream Codes {#xtream-codes}

Un compte Xtream Codes a besoin de l'adresse du serveur, de votre nom d'utilisateur et de votre mot de passe, que votre fournisseur vous donne. Le nom est votre propre étiquette pour le compte. Laissez cochée « Ajouter automatiquement l'URL XMLTV » pour ajouter le guide du fournisseur au Gestionnaire EPG en même temps.

Les comptes Xtream Codes vous donnent aussi la vidéo à la demande, le rattrapage là où le fournisseur l'offre, et l'état du compte sous Fichier > Informations du compte.

### Comptes Stalker Portal {#stalker-portal}

Un compte Stalker Portal a besoin de l'adresse du portail et de l'adresse MAC que votre fournisseur a enregistrée pour vous. Certains portails veulent aussi un nom d'utilisateur et un mot de passe. « Générer une MAC aléatoire » invente une nouvelle adresse MAC, utile seulement quand le fournisseur vous demande d'en choisir une. « Tenter d'ajouter le XMLTV du fournisseur » ajoute le guide du portail quand il en a un.

## Guide de programmes (EPG) {#epg}

Le guide de programmes, l'EPG, vous dit ce qui passe sur chaque chaîne maintenant et plus tard. Il provient de fichiers XMLTV publiés par votre fournisseur ou une autre source. Le programme les importe dans une base de données locale, puis l'utilise pour la description de l'épisode, À l'affiche maintenant, Afficher l'EPG…, les listes de rattrapage et les recherches.

Affichage > Associer le guide des programmes permet de choisir la chaîne du guide correspondant à la chaîne en direct sélectionnée. Recherchez un nom ou un identifiant, sélectionnez une entrée et validez avec OK. Utiliser l’association automatique supprime le choix manuel. Ce choix est mémorisé séparément pour chaque liste ou fournisseur et s’applique aux titres des programmes, au guide, aux recherches et aux enregistrements programmés. Si l’identifiant disparaît après un import, les programmes restent indisponibles jusqu’à la correction du choix ou au rétablissement de l’association automatique.

### Gestionnaire EPG {#epg-manager}

Fichier > Gestionnaire EPG (Ctrl+E) liste vos sources de guide.

- Ajouter un fichier : un fichier XMLTV sur votre ordinateur (.xml ou .xml.gz).
- Ajouter une URL : l'adresse Internet d'un guide XMLTV.

Utiliser aussi l'EPG indiqué par chaque liste de lecture : beaucoup de listes indiquent leur propre EPG dans leur première ligne. Tant que cette case est cochée (c'est le cas par défaut), ces EPG sont importés avec les sources ci-dessus, et un EPG que vous avez déjà ajouté n'est pas importé deux fois.

La touche Applications ou Shift+F10 sur une source ouvre son menu : Copier l'URL, Renommer (F2) et Supprimer (Suppr). Choisissez OK pour conserver vos modifications.

Modifier (Ctrl+E) change l'adresse d'un guide. Si les horaires d'un guide sont décalés d'une durée fixe, Options > Décalage horaire du guide les avance ou les retarde du nombre de minutes saisi, puis importe à nouveau les guides.

### Importer le guide {#import-epg}

Fichier > Importer l'EPG dans la base de données (Ctrl+I) télécharge chaque source de guide et la charge dans la base de données du guide. Cela s'exécute en arrière-plan ; vous pouvez continuer à regarder et à parcourir, et un message vous prévient à la fin. Les grands guides peuvent prendre plusieurs minutes.

Le guide est aussi rafraîchi automatiquement de temps en temps, en silence. Les chaînes sont rapprochées du guide par leur identifiant et leurs noms, y compris les variantes habituelles de pays et de qualité dans les noms de chaînes.

Si un guide importé n'apparaît pas pour une chaîne, vérifiez qu'une de vos sources la couvre, puis importez à nouveau. L'importation écrit un journal détaillé ; voir Dépannage.

### À l'affiche maintenant {#whats-on-now}

Dans le guide des programmes par horaire, indiquez la date et l’heure locales. Choisissez toutes les chaînes, les favoris ou une liste nommée, puis Afficher les émissions. Chaque ligne présente la chaîne, le titre et les heures de début et de fin. Vous pouvez programmer un enregistrement ou un rappel pour l’émission sélectionnée.

Fichier > À l'affiche maintenant (Ctrl+W) liste chaque émission à l'antenne en ce moment sur toutes les chaînes, sous la forme « émission - chaîne ».

- Taper des lettres saute à la première émission qui commence par elles.
- Tab passe au champ Filtre ; y taper resserre la liste sur les émissions ou chaînes correspondantes.
- Entrée ou le bouton Lire lit la chaîne.
- Programmer l'enregistrement, ou le menu de l'émission, programme son enregistrement.
- Échap ferme la fenêtre.

Dans le guide par horaire, choisissez une ligne puis Détails de l’émission pour lire le résumé, le titre et le numéro de l’épisode si le guide les fournit. Échap ramène à la ligne sélectionnée.

### Guide de la chaîne (Afficher l'EPG) {#channel-epg}

Afficher l'EPG…, dans le menu d'une chaîne, liste les émissions de cette chaîne de celle à l'antenne jusqu'où va le guide. L'émission à l'antenne vient en premier.

- Tab alterne entre la liste et la description de l'émission surlignée.
- La touche Applications ou Shift+F10 sur une émission propose Programmer l'enregistrement.
- Échap ferme la fenêtre.

Le rappel propose Rappeler dans 5 minutes et, avant le début, Rappeler au début de l’émission. Le report est enregistré et conservé après redémarrage ; il doit précéder la fin de l’émission. Fermer acquitte l’avis. L’application doit fonctionner ; ces rappels ne réveillent pas l’ordinateur.

Exporter vers un calendrier, dans le menu contextuel d’une émission ou pour un rappel sélectionné, enregistre un fichier .ics. Il contient le titre, la chaîne et les horaires de début et de fin en UTC, que le calendrier peut afficher dans son fuseau. Cela ne programme ni enregistrement ni réveil et ne lance pas la lecture.

Dans les rappels d’émissions, consultez les changements du guide pour comparer l’ancien horaire au nouveau, puis confirmez votre choix. Si le rappel a été reporté, vous pouvez conserver le décalage par rapport à la nouvelle heure de début ou rétablir le délai habituel. Cochez la case de notification pour être averti après les mises à jour du guide.

## Rattrapage {#catch-up}

Les chaînes qui tiennent une archive permettent de regarder des émissions déjà diffusées. Ces chaînes ont Rattrapage dans leur menu de la liste des chaînes. Il ouvre la fenêtre de rattrapage de la chaîne, qui liste ses émissions passées avec date et heure.

- Les flèches haut et bas parcourent les émissions.
- Entrée lit l'émission surlignée.
- La touche Applications ou Shift+F10 ouvre son menu : Ouvrir, pour la lire, et Télécharger, pour l'enregistrer en fichier.
- Tab passe à la description de l'émission et revient.
- Échap ferme la fenêtre.

Quand vous fermez le lecteur intégré après avoir regardé une émission de rattrapage, vous revenez à la liste de rattrapage à la même émission.

Jusqu'où vous pouvez remonter dépend de votre fournisseur, en général quelques jours.

### Téléchargements de rattrapage {#catch-up-downloads}

Télécharger enregistre une émission de rattrapage dans votre dossier de téléchargement (voir Enregistrements), nommée d'après la chaîne et la diffusion de l'émission. Chaque téléchargement a sa propre fenêtre avec la progression, le temps écoulé, le temps restant et la taille actuelle, tout dans un champ en lecture seule.

- Échap, ou fermer la fenêtre, la cache ; le téléchargement continue.
- Affichage > Afficher les téléchargements (Ctrl+Shift+D) ramène les fenêtres de téléchargement.
- Annuler arrête le téléchargement après vous avoir demandé confirmation. Un téléchargement annulé ne peut pas être repris.

Si un téléchargement échoue, la fenêtre dit pourquoi et réessaie automatiquement quelques fois quand le problème peut être passager. Beaucoup de fournisseurs n'autorisent qu'un flux à la fois ; arrêtez les autres lectures du même compte si un téléchargement est refusé.

## Lecteur intégré {#built-in-player}

Le lecteur intégré lit les chaînes à l'intérieur du programme. Il s'ouvre quand vous lisez une chaîne, sauf si Options > Afficher le lecteur avec Entrée est désactivé ; la lecture démarre alors sans montrer la fenêtre.

Le lecteur intégré lit les chaînes via VLC, donc VLC doit être installé sur votre ordinateur ; le programme n'inclut pas VLC lui-même. Si VLC est absent, la lecture d'une chaîne vous le signale au lieu d'échouer en silence : installez VLC 3.0 ou une version ultérieure et réessayez.

Ses contrôles, dans l'ordre de tabulation : Lecture/Pause, Arrêter, Enregistrer, Diffuser, Plein écran, le curseur de Volume et Choisir la piste audio.

Touches du lecteur :

- Espace : appuie sur le bouton ayant le focus, donc sur Lecture/Pause, met en pause et reprend.
- Ctrl+P : lire ou mettre en pause.
- Ctrl+S : arrêter.
- Ctrl+R : enregistrer ce que vous regardez, puis arrêter cet enregistrement.
- Flèches haut et bas : volume par pas de 2 %. Ctrl+Haut et Ctrl+Bas : pas de 5 %.
- A : piste audio suivante.
- S : piste de sous-titres suivante, y compris Off. Lecture > Sous-titres vous permet de choisir une piste ou de charger un fichier de sous-titres externe.
- Maj+S : activer ou désactiver la lecture des sous-titres.
- C : lire le sous-titre actuel, ou le dernier affiché.
- Page précédente et Page suivante : revenir sur les sous-titres déjà affichés, puis avancer de nouveau jusqu'au plus récent.
- I : annonce la chaîne actuelle, les horaires des programmes, le prochain programme et l'état de l'enregistrement.
- D : choisir le périphérique de sortie audio.
- Ctrl+C : diffuser vers un appareil.
- F11 : plein écran activé ou désactivé. Échap quitte le plein écran.
- Ctrl+W : masquer la fenêtre du lecteur ; la lecture continue.
- Ctrl+Q : fermer le lecteur et arrêter la lecture.

Les mêmes commandes se trouvent dans le menu Lecture du lecteur. Le lecteur se reconnecte tout seul quand un flux en direct se coupe, et garde la piste audio que vous avez choisie.

Activer / Désactiver le son coupe le son du lecteur intégré sans interrompre la lecture ni l’enregistrement. Les raccourcis par défaut sont Ctrl+Maj+M dans la fenêtre principale et M dans le lecteur ; ils peuvent être modifiés dans les réglages des raccourcis. Le son reste coupé après un changement de chaîne ou une reconnexion. Lecteur > Mémoriser le volume de chaque chaîne est désactivé par défaut et conserve, une fois activé, votre réglage séparément pour chaque liste ou fournisseur. Les chaînes sans valeur mémorisée utilisent le volume général du lecteur. Le volume du lecteur d’écran n’est pas modifié.

Dans le menu Lecture du lecteur intégré, Ajouter un signet nommé mémorise la position actuelle d’un contenu à la demande ou d’un enregistrement local. Le déplacement et une durée connue sont nécessaires. Signets nommés affiche les signets du contenu actuel : Entrée ou Aller au signet rejoint la position ; Renommer et Supprimer gèrent l’entrée choisie. Chaque nom doit être unique pour ce contenu. Jusqu’à 1000 signets peuvent être conservés, indépendamment de la position de reprise automatique.

Si la mémoire tampon locale est active, Lecture > Enregistrer les dernières minutes crée un fichier MPEG-TS. Indiquez la durée en secondes et choisissez un nouveau nom de fichier. L’extrait commence au début d’un segment complet et peut donc démarrer un peu plus tôt. L’exportation peut être annulée.

N et P lisent la chaîne suivante et la chaîne précédente de la liste de la fenêtre principale. Maj+I ouvre Informations sur le flux, avec la taille de l'image, les formats vidéo et audio et la mémoire tampon. Dans le menu Lecture, Décalage audio corrige un son en avance ou en retard sur l'image dans le flux actuel, et Format de l'image change une image étirée ou écrasée jusqu'à la fermeture du lecteur.

### Pistes audio {#audio-tracks}

Les chaînes peuvent porter plusieurs pistes audio, comme d'autres langues ou l'audiodescription. Appuyez sur A pour passer à la piste suivante, utilisez Lecture > Piste audio, ou Tab jusqu'à Choisir la piste audio, qui nomme toujours la piste en lecture.

Une piste choisie est mémorisée pour cette chaîne et revient la prochaine fois. Pour les choisir automatiquement, voir Piste audio préférée.

### Lecture des sous-titres {#subtitle-speech}

Pendant la lecture d’un enregistrement MKV local, choisissez **Lire une piste de sous-titres intégrée à voix haute** dans le menu de lecture, puis sélectionnez la langue et la piste. Activez la lecture à voix haute des sous-titres pour entendre le texte en synchronisation avec l’enregistrement. Vous pouvez aussi réécouter le sous-titre actuel ou précédent. Les pistes constituées d’images sont signalées. Changer de source de sous-titres ou arrêter la lecture met fin à la lecture de cette piste.

Le texte des sous-titres apparaît dans la vidéo lorsque le flux le fournit. Lecture > Charger le fichier de sous-titres accepte un fichier de sous-titres externe. Activez Lecture > Lire les sous-titres à voix haute (Maj+S) et la voix sélectionnée lit chaque sous-titre d'un fichier SRT, ASS, SSA ou WebVTT chargé au moment où il apparaît, même lorsque la fenêtre du lecteur est masquée. Le sous-titre en cours s'affiche aussi sous forme de texte à la fin des commandes du lecteur. Le lecteur intégré ne peut pas encore lire à voix haute les sous-titres inclus dans le flux.

Lecture > Lire le sous-titre actuel (C) lit le sous-titre à l'écran, ou le dernier affiché s'il n'y en a aucun à l'écran. Lecture > Sous-titre précédent (Page précédente) et Sous-titre suivant (Page suivante) parcourent les sous-titres déjà affichés, pour réentendre une ligne manquée. Ils ne lisent jamais en avance sur la lecture et fonctionnent que Lire les sous-titres à voix haute soit activé ou non. Sous Windows, Options > Lecture des sous-titres > Débit de la voix de l’application… règle le débit de -10 à 10 ; 0 correspond au débit normal. La vitesse de lecture du média et les réglages du lecteur d’écran restent inchangés.

Lecture > Synchronisation des sous-titres (Ctrl+Maj+T) règle un décalage maximal de dix minutes dans chaque sens, en millisecondes par pas de 500 ms. Une valeur positive retarde l’affichage et la lecture vocale des fichiers de sous-titres. Réinitialiser règle zéro ; Annuler conserve la valeur précédente. Un nouveau média réinitialise le réglage. La vitesse du média et du lecteur d’écran reste inchangée.

Pendant la lecture d’un enregistrement local, le menu Lecture permet de rechercher du texte dans un fichier de sous-titres chargé ou dans une piste de texte intégrée. Sélectionnez un résultat et appuyez sur Entrée pour y accéder. La vitesse de lecture est réglable de 0,75× à 2×. Choisissez « Vitesse normale » pour revenir à 1×.

Dans Lecture, **Enregistrer la transcription des sous-titres** exporte la piste textuelle avec ses repères temporels. Dans les résultats de recherche, sélectionnez des lignes et choisissez **Enregistrer les sous-titres sélectionnés**. Pour atteindre un repère, sélectionnez une seule ligne et appuyez sur Entrée.

### Périphérique de sortie audio {#audio-output-device}

Lecture > Périphérique de sortie audio… (D) choisit les haut-parleurs ou le casque que le lecteur utilise, par exemple pour éloigner le son du téléviseur de votre lecteur d'écran. Par défaut du système suit le périphérique par défaut de Windows. Le choix est mémorisé.


### Égaliseur {#equalizer}

Dans la fenêtre du lecteur, ouvrez Lecture > Égaliseur pour façonner le son du lecteur intégré. Parcourez les contrôles avec Tab : un interrupteur Activer l'égaliseur, un choix de Préréglage (Plat, Renforcement des graves, Renforcement des aigus, Clarté vocale, Classique, Rock, Pop, Dance, Doux et Casque), un curseur Préamplificateur et dix curseurs de bande de 60 Hz à 16 kHz. Les touches fléchées règlent le curseur focalisé d'un décibel, de -20 à +20, et chaque curseur annonce sa bande et sa valeur. Les changements s'entendent immédiatement ; choisir un préréglage active l'égaliseur, et déplacer un curseur transforme le préréglage en Personnalisé. Réinitialiser remet chaque curseur à zéro. OK enregistre vos réglages ; Annuler, ou Échap, restaure les réglages avec lesquels la boîte de dialogue s'est ouverte. Vos réglages sont mémorisés entre les sessions et s'appliquent à chaque chaîne que le lecteur intégré joue. Les lecteurs externes gardent leurs propres réglages de son, l'égaliseur ne change donc pas ce qu'ils jouent.

### Piloter le lecteur depuis la fenêtre principale {#player-from-main-window}

Le menu Lecteur de la fenêtre principale agit sur le lecteur intégré sans basculer vers lui :

- Afficher le lecteur intégré : Ctrl+Shift+J.
- Lecture/Pause : Ctrl+Shift+P.
- Arrêter : Ctrl+Shift+S.
- Diffuser / Connecter… : Ctrl+Shift+C.
- Ctrl+Haut et Ctrl+Bas changent le volume.

## Lecteur multimédia {#media-player}

Options > Lecteur multimédia à utiliser choisit ce qui lit vos chaînes : le Lecteur intégré, ou un lecteur externe comme VLC, MPC, MPC-BE, MPV, PotPlayer, Kodi ou SMPlayer. Lecteur personnalisé… permet de choisir n'importe quel autre programme par son fichier.

L'enregistrement, les téléchargements de rattrapage et la diffusion fonctionnent pareil quel que soit le lecteur choisi. Les fonctions de piste audio et les touches du lecteur décrites dans ce guide appartiennent au lecteur intégré.

## Piste audio préférée {#preferred-audio-track}

Options > Piste audio préférée fait choisir une piste audio par le lecteur intégré lui-même.

- « Préférer une piste d'audiodescription lorsque la chaîne en propose une » choisit l'audiodescription partout où elle est offerte. Il reconnaît les noms que les fournisseurs utilisent réellement en plusieurs langues, comme audio description, AD, Audiodeskription et Hörfilm, ainsi que le marquage que les diffuseurs posent sur ces pistes.
- Le champ de texte accepte des noms de pistes ou des langues, les plus voulus en premier, séparés par des virgules, par exemple : audio description, French. Laissez-le vide pour garder la piste avec laquelle une chaîne démarre.

Une piste choisie à la main dans le lecteur est mémorisée pour cette chaîne et prime sur ces règles la prochaine fois que vous la regardez. La dernière piste choisie n'importe où sert pour les chaînes où vous n'en avez jamais choisi.

Les enregistrements suivent le même choix. Un enregistrement audio seul garde l'unique piste que vous auriez entendue, et un enregistrement vidéo garde toutes les pistes en marquant celle-ci par défaut.

## Enregistrements {#recordings}

Sélectionnez un ou plusieurs enregistrements dans la bibliothèque et ajoutez-les à la file de lecture. Ouvrez la file pour en vérifier l’ordre. Déplacez la sélection avec Ctrl+Flèche haut ou bas et retirez-la avec Suppr. Chaque enregistrement démarre au début. L’arrêt du lecteur interrompt la séquence. Vous pouvez aussi demander l’arrêt à la fin de l’enregistrement en cours. La file s’arrête si un fichier manque, a changé ou est encore en cours d’enregistrement. Dans **Chapitres de l’enregistrement**, sélectionnez un chapitre d’après son nom et son heure de début, puis appuyez sur Entrée.

Dans la bibliothèque d’enregistrements, sélectionnez un fichier et ouvrez la liste des incidents horodatés. Appuyez sur Entrée sur un incident pour lancer le lecteur intégré à cet endroit. Les positions estimées sont signalées. Le journal correspondant au fichier est nécessaire.

Le programme peut enregistrer n'importe quelle chaîne dans un fichier pendant que vous regardez autre chose, ou sans rien lire du tout.

- Enregistrements > Démarrer l'enregistrement (Ctrl+Shift+R) enregistre la chaîne surlignée. Appuyé de nouveau, il s'arrête.
- Enregistrer dans le menu d'une chaîne fait pareil, et Enregistrer dans le lecteur intégré (Ctrl+R) enregistre ce que vous regardez.
- Enregistrements > Arrêter l'enregistrement arrête l'enregistrement de la chaîne surlignée, et Arrêter tous les enregistrements les arrête tous.
- Enregistrements > Ouvrir le dossier des enregistrements ouvre le dossier où les fichiers sont enregistrés.
- Enregistrements > Définir le dossier de téléchargement… choisit ce dossier. Les téléchargements de rattrapage y vont aussi.
- Chaque enregistrement écrit un fichier journal dans le dossier logs du dossier des enregistrements. Si un enregistrement se termine par un avertissement ou une erreur, son message contient un résumé des lignes d'avertissement, d'erreur et d'erreur fatale trouvées dans le journal. Ouvrez le journal pour les détails. Le journal se termine par un résumé : la durée prévue de l'enregistrement, sa durée réelle, et tous les avertissements et erreurs regroupés par type, avec les moments où ils se sont produits.

Enregistrer ce que vous regardez dans le lecteur intégré utilise la même connexion au fournisseur ; cela fonctionne donc même avec les comptes qui n'autorisent qu'un flux à la fois.

Quand vous arrêtez un enregistrement ou quittez l’application, celle-ci laisse le temps de terminer l’écriture du fichier. Le délai dépend du fichier et du format d’enregistrement.

Enregistrements > Surveillance de l’espace d’enregistrement vérifie l’espace libre toutes les cinq secondes pendant l’enregistrement. L’avertissement est activé par défaut en dessous de 1024 MiB. L’arrêt automatique est désactivé par défaut ; activez-le et choisissez un seuil, initialement de 256 MiB, pour demander la fermeture propre des fichiers avant que le lecteur soit plein. Le seuil d’avertissement ne doit pas être inférieur au seuil d’arrêt. Un avertissement commun concerne tous les enregistrements sur un même lecteur ; si l’arrêt est activé, ils sont tous arrêtés. Cette vérification ne réserve pas d’espace et ne garantit pas la fermeture des fichiers sur un lecteur plein ou déconnecté.

Enregistrements > Bibliothèque des enregistrements affiche les fichiers terminés de 20 dossiers au maximum, dont le dossier d’enregistrement actuel. Ajouter un dossier ajoute un dossier existant sans changer la destination des nouveaux enregistrements. Retirer le dossier de la bibliothèque conserve ses fichiers. Le dossier d’enregistrement actuel ne peut pas être retiré.

Recherchez par titre, chaîne ou date. Lire / Reprendre ouvre le fichier et propose sa position mémorisée, si elle existe. La durée et l’état sont affichés lorsqu’ils sont connus ; les anciens fichiers peuvent indiquer Inconnu. Les enregistrements en cours et les fichiers ouverts dans le lecteur intégré sont exclus. Renommer le titre modifie uniquement le titre affiché, en conservant le nom du fichier, la position et les signets. Actualiser recharge la liste.

Déplacer dans la corbeille des enregistrements place le fichier dans la corbeille de l’application à l’intérieur de son dossier d’enregistrement, sans libérer d’espace. Afficher les enregistrements supprimés les rend visibles. Restaurer l’enregistrement remet le fichier dans son dossier d’origine sans écraser un fichier existant. Dans cette vue, Supprimer le fichier d’enregistrement le supprime définitivement après confirmation. Retirer une entrée des Enregistrements programmés ne supprime pas le fichier multimédia.

Tous les dossiers d’enregistrements réunit les dossiers configurés. Filtrez par état et triez par date, titre, durée ou taille ; Ordre décroissant inverse le tri. Ctrl+A sélectionne toutes les lignes visibles ; le nombre et la taille totale sont affichés. Corbeille, suppression définitive et restauration acceptent plusieurs fichiers ; lecture et renommage exigent une seule sélection. L’analyse et le filtrage s’effectuent en arrière-plan ; fermer ne suspend pas une action confirmée.

Bibliothèque d’enregistrements > Exporter la liste au format CSV enregistre la liste filtrée et triée avec titre, chaîne, date, durée, état et taille. Les chemins et URL de diffusion sont exclus ; les préfixes de formules dans le texte sont protégés. À la fermeture, la bibliothèque mémorise le dossier, la recherche, le filtre et le tri. Les enregistrements supprimés sont toujours masqués à la réouverture. Les exports sont effectués uniquement sur demande, sans réexaminer les médias.

Dans l’éditeur de la file, **Enregistrer la file** conserve les enregistrements restants dans leur ordre. La même fenêtre permet de charger ou de supprimer une file enregistrée. Chaque fichier est vérifié à son tour. Dans **Notifications d’enregistrement**, choisissez une boîte de dialogue, une annonce ou seulement l’historique pour les débuts et fins d’enregistrement réussis. Pour enregistrer un extrait, créez un signet nommé dans un fichier local, choisissez **Enregistrer un extrait** dans Lecture, puis définissez les bornes. La vidéo et l’audio sont enregistrés dans un nouveau MKV en arrière-plan.

### Format d'enregistrement {#recording-formats}

Enregistrements > Format d'enregistrement choisit comment les enregistrements sont sauvegardés :

- Qualité du fournisseur (copie, MKV) : le flux exactement tel que diffusé, avec toutes les pistes audio et de sous-titres. Garde tout ce que le fournisseur envoie.
- Le format MP4 conserve la vidéo et encode toutes les pistes audio en AAC avec un débit cible de 192 kbit/s par piste. Les sous-titres et le télétexte sont exclus. Le format MKA conserve toutes les pistes audio dans leur encodage d’origine.
- Réencodage x264 (MKV ou MP4) : un fichier réencodé plus petit. Utilise beaucoup plus de temps processeur.
- Audio seulement (MP3 V0, FLAC, WAV, AAC M4A ou Opus) : le son seul, utile pour la radio.

### Enregistrements programmés {#scheduled-recordings}

Dans les enregistrements programmés, **Vérifier les changements du guide** recherche l’émission sur la même chaîne jusqu’à six heures avant ou après l’heure initiale. Comparez les horaires, les marges et les éventuels conflits avant de confirmer. Les enregistrements manuels et ceux qui se répètent à heure fixe conservent leurs horaires. Vous pouvez activer les notifications après une mise à jour du guide. La recherche d’une autre diffusion inclut celles proposées à la même heure par une autre source. Si le compte a une limite, le nombre de connexions nécessaires et le maximum autorisé sont indiqués.

Dans le menu contextuel d’un enregistrement récurrent en attente, choisissez Ignorer uniquement cette occurrence. Après confirmation, l’application indique le prochain horaire. Vous pouvez récupérer un enregistrement manqué, en échec ou partiel dans un fichier distinct si l’émission figure encore dans les archives et qu’une connexion d’enregistrement est disponible.

Pour enregistrer une émission à venir, choisissez Programmer l'enregistrement sur une émission dans Afficher l'EPG…, À l'affiche maintenant ou une ligne d'émission dans les résultats de recherche. Programmer l'enregistrement sur une chaîne ouvre son guide pour que vous choisissiez d'abord l'émission.

Enregistrements > Enregistrements programmés… liste chaque enregistrement programmé, en cours et terminé avec son heure, son titre, sa chaîne, son état et son format.

- La touche Applications ou Shift+F10 sur un enregistrement ouvre son menu : Actualiser, Annuler et Supprimer.
- Les menus des programmes dans View EPG et À l'affiche maintenant proposent Enregistrer chaque jour, Enregistrer chaque semaine et Enregistrer la série à côté de Programmer l'enregistrement. Tant que l’application est ouverte, une règle de série recherche les prochaines émissions du même titre sur cette chaîne. Un épisode déjà programmé, en cours d’enregistrement ou enregistré avec succès n’est pas programmé à nouveau ; son numéro, son titre ou sa description permet de repérer les rediffusions.
- Vous pouvez sélectionner plusieurs enregistrements ; Ctrl+A sélectionne toutes les lignes.
- Suppr ou Suppr du pavé numérique demande une confirmation, puis retire les enregistrements sélectionnés. Si certains sont encore en cours, le programme les arrête d'abord.
- Échap ferme la fenêtre.

Les enregistrements programmés démarrent tout seuls pendant que le programme tourne, même réduit dans la barre d'état système. La fenêtre s'actualise d'elle-même à l'ouverture et chaque fois qu'un enregistrement démarre, se termine ou est annulé ; la commande Actualiser est donc rarement utile.

Enregistrements > Limites de connexions pour les enregistrements réserve de 1 à 64 connexions aux enregistrements par compte fournisseur ; 0 n’impose aucune limite supplémentaire. Prévoyez la lecture et les autres appareils : ce réglage ne détecte pas la limite réelle du fournisseur. La programmation vérifie le pic de connexions simultanées des enregistrements du même compte identifié. Un dépassement exige confirmation ; sans quota connu, l’avertissement habituel de chevauchement apparaît. Si le quota est atteint, un nouvel enregistrement est refusé et les autres continuent. Un enregistrement utilisant le tampon local du lecteur ne compte pas comme une connexion supplémentaire. Les protections existantes des comptes limités à un flux restent applicables.

Le programme demande confirmation avant de se fermer si des enregistrements programmés attendent encore de démarrer, car ils ne peuvent démarrer que pendant que le programme tourne. Si vous le fermez quand même, ces enregistrements ne démarreront pas.

Un fichier non vide ne suffit pas à prouver la réussite d’un enregistrement. Les captures interrompues portent l’état Partiel et leurs fichiers sont conservés ; un arrêt volontaire porte l’état Arrêté par l’utilisateur. Les épisodes échoués, manqués ou partiels peuvent être programmés lors d’une diffusion ultérieure, sans réessayer continuellement la même diffusion. L’actualisation conserve la sélection multiple et la confirmation de suppression indique le nombre d’entrées concernées, même lorsque seule une partie de la liste est sélectionnée.

Si l’enregistrement d’une annulation, suppression ou modification de répétition échoue, la programmation précédente est conservée et une erreur s’affiche. Un planning illisible est sauvegardé séparément avant toute nouvelle sauvegarde. Si cette copie échoue aussi, les modifications sont bloquées pour protéger l’original. Vérifiez l’espace libre et les autorisations avant de redémarrer.

Sous Windows, Enregistrements > Empêcher la mise en veille automatique pendant l’enregistrement est activé par défaut. L’application demande à Windows de rester éveillé pendant les enregistrements, sans maintenir l’écran allumé ni empêcher une veille déclenchée par l’utilisateur, notamment en fermant le capot d’un portable.

Sortir de veille pour les enregistrements programmés (Windows) est désactivé par défaut. Une fois activé, il demande un minuteur de réveil 60 secondes avant le début du prochain enregistrement, marge de début comprise. L’application doit rester ouverte ; le matériel et les réglages d’alimentation doivent prendre en charge ces minuteurs. Un ordinateur arrêté ne peut pas être démarré. Modifier ou annuler la programmation met le minuteur à jour ; quitter l’application le supprime.

Conflits d’enregistrement, dans Enregistrements programmés, présente les chevauchements de l’entrée sélectionnée, marges comprises. Les détails indiquent la chaîne, l’alias du compte et la période réelle. Modifier les horaires ouvre l’éditeur existant. La confirmation propose ces détails et Programmer quand même. Un budget connu limite la comparaison au même compte ; sinon, les chevauchements ne prétendent pas représenter une limite du fournisseur.

Choisissez les jours de répétition dans Programmer par horaire, ou dans Enregistrements programmés > Répéter les jours choisis pour un enregistrement en attente qui n’est pas une règle de série. Sans jour sélectionné, l’enregistrement est unique. À la création, le premier départ doit correspondre à un jour choisi. Les répétitions conservent les horaires locaux, les passages à minuit et les marges ; les périodes inexistantes lors du changement d’heure sont ignorées. L’application doit rester ouverte. Les limites de connexions restent applicables.

Sélectionnez Chercher une autre diffusion dans le menu contextuel d’un enregistrement prévu ou dans la fenêtre des conflits. La recherche porte sur les 14 prochains jours. Un numéro d’épisode identique désigne le même épisode. Un titre identique seul indique une rediffusion possible. Vérifiez l’horaire et les conflits avant de confirmer. Les autres occurrences gardent leur horaire.

Dans le menu contextuel des enregistrements programmés, vous pouvez suspendre une règle récurrente ou une série entre deux dates incluses. L’enregistrement reprend à la prochaine diffusion prévue. Vous pouvez lever la suspension plus tôt. Sélectionnez plusieurs enregistrements à venir pour les exporter dans un seul fichier .ics avec leurs marges. À la fermeture, l’application demande confirmation avant d’arrêter un enregistrement en cours et termine l’écriture des fichiers. Avant de confirmer, vous pouvez consulter les horaires du premier enregistrement suspendu et du premier enregistrement après la pause, s’ils sont connus.

Dans Enregistrements programmés, utilisez Ctrl+F pour filtrer par titre ou chaîne. Affichez les sept prochains jours, les échecs et enregistrements partiels ou les règles suspendues. Effacez la recherche et choisissez Tout pour retrouver la liste complète.

### Marge de programmation {#schedule-padding}

Les émissions commencent et finissent rarement exactement à l'heure. Enregistrements > Marge de programmation… fixe combien de minutes avant une émission un enregistrement programmé commence, et combien de minutes après sa fin il continue d'enregistrer. Les enregistrements manuels ne sont pas concernés. Les téléchargements de rattrapage utilisent les mêmes minutes : la plage d'archive demandée au fournisseur est élargie d'autant chaque fois qu'il peut la fournir, et le téléchargement est relancé quand le fichier reçu est plus court que l'émission.

Dans le menu contextuel d’un enregistrement prévu, choisissez Marges de cet enregistrement. Les horaires d’origine de l’émission sont conservés. Pour un enregistrement récurrent, vous pouvez également appliquer ces marges aux prochaines occurrences.

### Éteindre après les enregistrements {#shutdown-after-recordings}

Enregistrements > Éteindre l'ordinateur à la fin des enregistrements éteint l'ordinateur une fois que chaque enregistrement en cours et programmé est terminé, utile pour un enregistrement de fin de soirée.

Il ne se déclenche jamais tant que quelque chose enregistre encore ou attend dans le planning. Le moment venu, une fenêtre décompte 60 secondes ; le focus est sur Annuler l'extinction, donc Entrée ou Échap l'arrête, et Éteindre maintenant n'attend pas. L'option se désactive toute seule une fois utilisée ou annulée.

## Diffusion {#casting}

La diffusion envoie une chaîne vers un téléviseur ou une enceinte de votre réseau : Chromecast et autres appareils Google Cast, enceintes AirPlay, rendereurs DLNA et UPnP, enceintes Sonos, lecteurs Roku et Kodi.

Fichier > Diffuser vers… analyse votre réseau et liste les appareils trouvés, chacun suivi de son type. Choisissez un appareil puis Connecter. Une fois connecté, la lecture d'une chaîne l'envoie vers l'appareil. Les enceintes, comme AirPlay et Sonos, diffusent le son de la chaîne. Choisir de nouveau Diffuser vers… déconnecte.

Le bouton Diffuser du lecteur intégré, Lecteur > Diffuser / Connecter… (Ctrl+Shift+C) et Ctrl+C dans le lecteur font pareil.

Pour la diffusion, l'ordinateur et l'appareil doivent être sur le même réseau.

## Informations du compte {#account-info}

Fichier > Informations du compte (Ctrl+Shift+A) montre l'état de vos comptes Xtream Codes et Stalker Portal : si le compte est actif, sa date d'expiration et les jours restants, s'il s'agit d'un essai, et combien de connexions il autorise et a ouvertes. Les comptes trouvés dans des adresses de listes sont aussi listés.

Choisissez un compte dans la liste ; ses détails apparaissent dans le champ en lecture seule en dessous. Actualiser redemande au fournisseur, et Copier les détails met les détails dans le presse-papiers. Les mots de passe ne sont jamais montrés.

## Options {#options}

Le menu Options contient les réglages du programme. Chacun est sauvegardé dès que vous le modifiez.

- Lecteur multimédia à utiliser : voir Lecteur multimédia.
- Piste audio préférée : voir Piste audio préférée.
- Langue : voir Langue.
- Réduire dans la barre d'état système : voir Barre d'état système.
- Afficher le lecteur avec Entrée : activé, lire une chaîne montre la fenêtre du lecteur intégré. Désactivé, la lecture démarre et le focus reste dans la liste des chaînes.
- Afficher l'URL du flux : ajoute le champ URL du flux après la description de l'épisode dans la fenêtre principale.
- Vérifier automatiquement les mises à jour : voir Mises à jour.
- Annonces automatiques : choisissez Aucune, Erreurs uniquement, Événements importants ou État détaillé pour les commentaires automatiques des joueurs et des chaînes. Le même menu active ou désactive séparément trois types d'annonces : Lecture, Sous-titres et Guide.
- Raccourcis clavier : modifiez la combinaison de touches d'une commande. Les raccourcis conflictuels sont rejetés ; redémarrez le programme après avoir enregistré.
- Paramètres d'exportation et paramètres d'importation : enregistrez ou restaurez une sauvegarde cryptée des listes de lecture, des sources de guide, des favoris et des préférences. Conservez le mot de passe de sauvegarde ; vous en avez besoin pour restaurer les informations d'identification du fournisseur. L'importation explique et enregistre d'abord une copie de récupération chiffrée et vérifiée de vos paramètres actuels avec un nouveau mot de passe que vous créez, puis demande le mot de passe existant de la sauvegarde à importer ; l'annulation laisse vos paramètres inchangés.
- Réglages de lecture et d'actualisation : la mémoire tampon du lecteur, la qualité de flux maximale, la fréquence d'actualisation des listes de lecture (toutes les trois heures par défaut) et du guide des programmes, et la lecture ou non de la dernière chaîne regardée au démarrage du programme.

### Langue {#language}

Options > Langue choisit la langue du programme. Automatique suit votre langue Windows ou du bureau et utilise l'anglais quand il n'y a pas de traduction pour elle. Le changement s'applique complètement après un redémarrage du programme.

Le programme est disponible en anglais, espagnol, arabe, portugais du Brésil, français, allemand, russe, turc, italien, polonais, hindi, chinois simplifié, japonais, hongrois et ukrainien. Les corrections et les nouvelles langues sont bienvenues ; voir Obtenir de l'aide.

### Barre d'état système {#system-tray}

Quand Options > Réduire dans la barre d'état système est activé, fermer ou réduire la fenêtre principale la cache dans la zone de notification au lieu de quitter, ainsi les enregistrements programmés continuent. Activez l'icône de la barre pour ramener la fenêtre. Son menu a aussi Restaurer, Commandes du lecteur, Arrêter l'(les) enregistrement(s) pendant qu'un enregistrement tourne, et Quitter. Quitter utilise la même confirmation que la fermeture de la fenêtre : chaque enregistrement en attente est cité avec son heure locale prévue, pour que vous puissiez annuler la sortie plutôt que de le manquer par erreur.

Pour quitter complètement le programme, utilisez Fichier > Quitter (Ctrl+Q).

## Mises à jour {#updates}

Sous Windows, le programme peut se mettre à jour lui-même. Aide > Vérifier les mises à jour… cherche une nouvelle version maintenant, et Options > Vérifier automatiquement les mises à jour vérifie en arrière-plan de temps en temps.

Lorsqu'une mise à jour est disponible, les nouveautés vous sont présentées et il vous est demandé si vous souhaitez l'installer. Le téléchargement est vérifié avant toute installation. Ensuite, une seule fenêtre de mise à jour reste à l'écran pendant toute l'opération : elle indique ce qui se passe à chaque étape, propose Annuler pendant le téléchargement, reste affichée pendant que le programme se ferme et que la mise à jour s'installe, et vous prévient quand la nouvelle version a démarré. Vos réglages, vos favoris et vos enregistrements sont conservés.

Sous Linux, installez plutôt le nouveau paquet par-dessus l'ancien.

Aide > Nouveautés liste les changements de chaque version, de la plus récente à la plus ancienne. Les titres de section sont toujours dans votre langue. Les notes des trois versions les plus récentes s'affichent dans votre langue une fois traduites, ce qui peut arriver peu après une publication ; d'ici là, et pour les versions plus anciennes, elles sont en anglais.

## Dépannage {#troubleshooting}

- Aide > Ouvrir le dossier des journaux ouvre le dossier avec les fichiers journaux du programme, y compris le journal des importations de guide et un journal par enregistrement.
- Aide > Copier le journal et les informations de débogage copie un rapport avec la version du programme, votre système et des lignes de journal récentes dans le presse-papiers, prêt à coller dans un rapport de bogue. Il contient vos adresses de flux, qui peuvent inclure votre identifiant fournisseur ; vérifiez-le avant de le partager publiquement.

Problèmes courants :

- Une chaîne ne se lit pas : beaucoup de fournisseurs n'autorisent qu'un flux par compte à la fois. Arrêtez les autres lectures, enregistrements ou téléchargements du même compte et réessayez.
- Une chaîne n'a pas de guide : vérifiez qu'une de vos sources EPG la couvre, et importez le guide à nouveau.
- La lecture saccade : le lecteur intégré règle son tampon tout seul. Vous pouvez augmenter internal_player_buffer_seconds et internal_player_max_buffer_seconds dans iptvclient.conf pour un tampon plus patient.
- Le rattrapage dit que l'émission n'est pas disponible : elle est probablement plus ancienne que l'archive de votre fournisseur.

## Raccourcis clavier {#keyboard-shortcuts}

Partout :

- F1 : aide sur ce que vous utilisez.

Fenêtre principale :

- Ctrl+M : Gestionnaire de listes de lecture.
- Ctrl+E : Gestionnaire EPG.
- Ctrl+I : Importer l'EPG dans la base de données.
- Ctrl+W : À l'affiche maintenant.
- Ctrl+Shift+A : Informations du compte.
- Ctrl+D : ajouter la chaîne sélectionnée aux favoris, ou la retirer.
- Suppr : retirer la chaîne sélectionnée des favoris, dans la catégorie Favoris.
- Ctrl+Shift+R : démarrer ou arrêter l'enregistrement de la chaîne sélectionnée.
- Ctrl+Shift+D : montrer les fenêtres de téléchargement de rattrapage.
- Ctrl+Shift+J : montrer le lecteur intégré.
- Ctrl+0 : revenir à la chaîne précédente. Ctrl+H : choisissez une chaîne récemment regardée. Ctrl+G : saisissez un numéro de chaîne.
- Ctrl+Page suivante et Ctrl+Page précédente : chaîne suivante et précédente dans la liste.
- Ctrl+Shift+I : annonce ce qui est en cours de lecture maintenant et ensuite, y compris l'état de l'enregistrement.
- Ctrl+Shift+P : lire ou mettre en pause le lecteur intégré.
- Ctrl+Shift+S : arrêter le lecteur intégré.
- Ctrl+Shift+C : diffuser ou connecter.
- Ctrl+Haut et Ctrl+Bas : volume du lecteur intégré.
- Entrée : lire la chaîne sélectionnée.
- Touche Applications ou Shift+F10 : le menu de la chaîne.
- Ctrl+Q : quitter.

Lecteur intégré :

- Espace : appuyer sur le bouton ayant le focus, comme Pause.
- Ctrl+P : lire ou mettre en pause.
- Ctrl+S : arrêter.
- Ctrl+R : enregistrer.
- S: Cycle des pistes de sous-titres. I: Annoncez ce qui se joue. Maj+S : lire les sous-titres à voix haute. C : lire le sous-titre actuel. Page précédente et Page suivante : sous-titres précédents et suivants.
- N et P : chaîne suivante et précédente. Maj+I : informations sur le flux.
- Haut et Bas : volume par pas de 2 % ; avec Ctrl, pas de 5 %.
- A : piste audio suivante.
- D : périphérique de sortie audio.
- Ctrl+C : diffuser.
- F11 : plein écran ; Échap quitte le plein écran.
- Ctrl+W : masquer le lecteur.
- Ctrl+Q : fermer le lecteur.

Listes de sources dans le Gestionnaire de listes de lecture et le Gestionnaire EPG :

- F2 : renommer.
- Suppr : supprimer.
- Ctrl+E : modifier.

## Obtenir de l'aide {#support}

Questions, rapports de bogues et nouvelles des versions :

- Le groupe Telegram SerrebiProjects : https://t.me/SerrebiProjects
- Rapports de bogues et suggestions sur GitHub : https://github.com/serrebidev/Accessible-IPTV-Client/issues

Aide > À propos… montre la version en cours d'exécution et lie les deux. Quand vous signalez un problème, Aide > Copier le journal et les informations de débogage donne les détails nécessaires pour le retrouver. Aide > Signaler un problème sur GitHub demande un titre et une description, puis ouvre la page de nouveau ticket GitHub avec les deux remplis et votre version ajoutée ; connectez-vous et appuyez sur « Create ».

Si le navigateur ne s’ouvre pas, choisissez « Réessayer » ou « Copier le signalement » pour conserver le titre et la description.

## Outils personnels {#personal-tools}

Dans une liste de favoris nommée, sélectionnez une chaîne indisponible, puis Réassocier une chaîne indisponible. Recherchez sa remplaçante et confirmez votre choix. L’entrée conserve sa place dans la liste.

Gardez l’application ouverte pour les enregistrements programmés, rappels et alertes de recherches enregistrées. Les rappels et alertes de recherche ne réveillent pas l’ordinateur. Les enregistrements peuvent demander un minuteur de réveil sous Windows si l’option décrite dans Enregistrements programmés est activée.

- Enregistrements > Programmer selon l'heure fonctionne sans guide. Saisissez l'heure locale au format AAAA-MM-JJ HH:MM et choisissez l'occurrence en cas de changement d'heure. Modifier les horaires change une programmation ou la fin d'un enregistrement en cours. Confirmez les conflits de connexion selon Enregistrements programmés ; durée maximale : sept jours.
- En lecture à la demande, Ctrl+Left/Right déplace de 10 secondes, Ctrl+Shift+Left/Right de 60 secondes, Ctrl+T ouvre le choix du temps et T annonce les durées écoulée, totale et restante. Les raccourcis sont configurables. Le flux doit permettre le déplacement et fournir sa durée ; le direct reste inchangé.
- Affichage > Listes de favoris gère jusqu'à 50 listes nommées de 2000 chaînes, séparées des favoris existants. Sélectionnez une chaîne avant d'ouvrir la fenêtre pour l'ajouter. Monter/Descendre ou Ctrl+Up/Down change l'ordre. Les chaînes absentes restent dans la liste mais ne peuvent être lues avant leur retour.
- Affichage > Recherches de programmes enregistrées conserve jusqu'à 30 recherches dans les titres ou descriptions, sur toutes les chaînes, la chaîne choisie ou un instantané d'une liste de favoris. Après les imports du guide et toutes les 15 minutes, les 14 prochains jours sont examinés. Limite : 500 résultats par recherche ; affinez si nécessaire. Les réglages d'annonce contrôlent les nouveaux résultats. Ceux-ci permettent de créer des rappels ou des enregistrements.
- L'export chiffré inclut désormais les programmations, rappels et historiques de recherche, sans fichiers multimédias. L'import affiche les nombres remplacés et ferme l'application ; rouvrez-la pour terminer. Terminez d'abord les enregistrements et téléchargements. Les enregistrements passés ou déjà démarrés ne reprennent pas. Les anciennes sauvegardes remplacent uniquement les paramètres et conservent les programmations et rappels locaux. Avant l'importation, une copie de récupération chiffrée et vérifiée de vos paramètres actuels est enregistrée avec son propre nouveau mot de passe ; ce n'est qu'ensuite que vous choisissez la sauvegarde et saisissez son mot de passe existant. Les mots de passe vides ou non concordants peuvent être corrigés et réessayés, ou annulés sans modifier vos paramètres.

Affichage > Historique des notifications conserve les 200 dernières notifications mises en file pendant la session actuelle. Sélectionnez une entrée pour lire Détails ; Actualiser recharge la liste et Copier les détails copie le texte. Les identifiants reconnaissables dans les URL et les lignes d’authentification sont masqués dans l’historique et le texte copié. Cela ne garantit pas l’absence de données privées dans tout message. Effacer l’historique demande confirmation. L’historique disparaît à la fermeture ; les fichiers journaux existants restent inchangés.

L’écriture des rappels et de l’historique des recherches, le chiffrement des sauvegardes et leurs opérations sur fichiers s’effectuent en arrière-plan. Un échec d’écriture conserve les données précédentes. Les entrées dont l’état est invalide sont ignorées après conservation du fichier d’origine ; si celle-ci échoue, les modifications sont bloquées. L’index des enregistrements partage une limite de taille en lecture et en écriture ; un remplacement trop volumineux n’écrase pas l’ancien index.
