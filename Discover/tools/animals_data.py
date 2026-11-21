"""Rare animals: (Wikipedia title, slug, German name, scientific name, where it lives, short fact)."""

SAEUGETIERE = [
    ("Okapi", "okapi", "Okapi", "Okapia johnstoni", "Regenwälder der DR Kongo", "Nächster lebender Verwandter der Giraffe, trotz der Zebra-Streifen an den Beinen."),
    ("Aye-aye", "fingertier", "Fingertier", "Daubentonia madagascariensis", "Madagaskar", "Klopft Holz ab und angelt Insektenlarven mit dem extrem dünnen Mittelfinger."),
    ("Fossa", "fossa", "Fossa", "Cryptoprocta ferox", "Madagaskar", "Das grösste Raubtier Madagaskars, mit Katzen nur entfernt verwandt."),
    ("Saiga_antelope", "saiga", "Saiga-Antilope", "Saiga tatarica", "Steppen Kasachstans, Russlands und der Mongolei", "Die aufgeblähte Nase wärmt und filtert die Luft."),
    ("Numbat", "numbat", "Numbat", "Myrmecobius fasciatus", "Südwestaustralien", "Ein Beuteltier, das sich fast nur von Termiten ernährt und tagaktiv ist."),
    ("Malayan_tapir", "schabrackentapir", "Schabrackentapir", "Tapirus indicus", "Regenwälder Südostasiens (Malaiische Halbinsel, Sumatra)", "Der einzige Tapir ausserhalb Amerikas, mit weissem „Sattel“."),
    ("Maned_wolf", "maehnenwolf", "Mähnenwolf", "Chrysocyon brachyurus", "Savannen Südamerikas (Brasilien, Paraguay, Argentinien)", "Ist kein Wolf und kein Fuchs, sondern eine eigene Art mit sehr langen Beinen."),
    ("Binturong", "binturong", "Binturong (Marderbär)", "Arctictis binturong", "Wälder Südostasiens", "Sein Duft erinnert an Popcorn."),
    ("Dugong", "dugong", "Gabelschwanzseekuh (Dugong)", "Dugong dugon", "Küstengewässer des Indopazifiks", "Weidet Seegras; vermutlich Ursprung der Seejungfrauen-Legenden."),
    ("Gerenuk", "gerenuk", "Giraffengazelle (Gerenuk)", "Litocranius walleri", "Ostafrika (Somalia, Äthiopien, Kenia, Tansania)", "Frisst oft auf den Hinterbeinen stehend Blätter von Büschen."),
    ("Pallas's_cat", "manul", "Manul (Pallaskatze)", "Otocolobus manul", "Steppen und Gebirge Zentralasiens", "Wirkt wegen des dichten Fells und der flachen Stirn sehr rundlich."),
    ("Indian_pangolin", "schuppentier", "Indisches Schuppentier", "Manis crassicaudata", "Südasien", "Das einzige Säugetier mit Schuppen aus Keratin; eines der am meisten gewilderten Tiere."),
    ("Babirusa", "hirscheber", "Hirscheber (Babirusa)", "Babyrousa", "Sulawesi und Nachbarinseln (Indonesien)", "Die oberen Eckzähne wachsen durch die Schnauze nach oben."),
    ("Proboscis_monkey", "nasenaffe", "Nasenaffe", "Nasalis larvatus", "Mangroven und Wälder auf Borneo", "Die grosse Nase der Männchen dient als Signal und Resonanzraum."),
    ("Takin", "takin", "Takin", "Budorcas taxicolor", "Hochgebirge des Himalayas und Chinas", "Nationaltier Bhutans; sieht aus wie eine Mischung aus Gnu und Ziege."),
    ("Markhor", "markhor", "Schraubenziege (Markhor)", "Capra falconeri", "Gebirge Pakistans, Afghanistans und Zentralasiens", "Nationaltier Pakistans, mit korkenzieherartigen Hörnern."),
    ("Przewalski's_horse", "przewalski-pferd", "Przewalski-Pferd", "Equus ferus przewalskii", "Steppen der Mongolei (wieder ausgewildert)", "Die letzte noch lebende Wildpferdart, war zeitweise in der Wildnis ausgestorben."),
    ("Gelada", "dschelada", "Dschelada (Blutbrustpavian)", "Theropithecus gelada", "Hochland Äthiopiens", "Grasfresser unter den Primaten, lebt in grossen Gruppen auf Felsklippen."),
    ("Aardwolf", "erdwolf", "Erdwolf", "Proteles cristata", "Ost- und Südafrika", "Eine Hyänenart, die fast nur Termiten frisst."),
    ("Caracal", "karakal", "Karakal", "Caracal caracal", "Afrika, Naher Osten und Indien", "Kann Vögel im Sprung aus der Luft schnappen; Pinselohren."),
    ("Bat-eared_fox", "loeffelhund", "Löffelhund", "Otocyon megalotis", "Ost- und Südafrika", "Mit den riesigen Ohren hört er Termiten im Boden."),
    ("Short-beaked_echidna", "ameisenigel", "Kurzschnabeligel (Ameisenigel)", "Tachyglossus aculeatus", "Australien und Neuguinea", "Ein eierlegendes Säugetier."),
]

VOEGEL = [
    ("Shoebill", "schuhschnabel", "Schuhschnabel", "Balaeniceps rex", "Sümpfe in Zentral- und Ostafrika", "Wartet regungslos auf Lungenfische und andere Beute."),
    ("Kakapo", "kakapo", "Kakapo", "Strigops habroptilus", "Neuseeland (Schutzinseln)", "Der schwerste Papagei der Welt, flugunfähig und nachtaktiv."),
    ("Hoatzin", "hoatzin", "Hoatzin (Schopfhuhn)", "Opisthocomus hoazin", "Sumpfwälder am Amazonas und Orinoco", "Junge haben Krallen an den Flügeln, mit denen sie klettern."),
    ("Secretarybird", "sekretaer", "Sekretär", "Sagittarius serpentarius", "Savannen Afrikas", "Ein Greifvogel, der am Boden läuft und Schlangen zu Tode stampft."),
    ("Kea", "kea", "Kea", "Nestor notabilis", "Berge der Südinsel Neuseelands", "Der einzige Alpenpapagei der Welt, sehr neugierig."),
    ("Southern_cassowary", "helmkasuar", "Helmkasuar", "Casuarius casuarius", "Regenwälder Neuguineas und Nordaustraliens", "Ein flugunfähiger Riesenvogel mit scharfen Krallen."),
    ("Bearded_vulture", "bartgeier", "Bartgeier", "Gypaetus barbatus", "Alpen, Pyrenäen, Kaukasus, Himalaya, Afrika", "Frisst vor allem Knochen und wurde in den Alpen wieder angesiedelt."),
    ("Wallcreeper", "mauerlaeufer", "Mauerläufer", "Tichodroma muraria", "Felswände der Gebirge Eurasiens, auch in den Alpen", "Klettert an Felsen und zeigt dabei leuchtend rote Flügelfedern."),
]

REPTILIEN = [
    ("Frilled_lizard", "kragenechse", "Kragenechse", "Chlamydosaurus kingii", "Nordaustralien und Südneuguinea", "Spreizt bei Gefahr den Kragen um den Hals ab."),
    ("Thorny_devil", "dornteufel", "Dornteufel", "Moloch horridus", "Wüsten Australiens", "Nimmt Wasser über die Haut auf, die es zum Mund leitet."),
    ("Tuatara", "tuatara", "Brückenechse (Tuatara)", "Sphenodon punctatus", "Inseln vor Neuseeland", "Ein „lebendes Fossil“, einziger Überlebender einer uralten Reptiliengruppe."),
    ("Gharial", "gangesgavial", "Gangesgavial", "Gavialis gangeticus", "Flüsse in Nordindien und Nepal", "Krokodil mit extrem schmaler Schnauze zum Fischfang."),
    ("Chinese_giant_salamander", "riesensalamander", "Chinesischer Riesensalamander", "Andrias davidianus", "Bergbäche in China", "Der grösste Lurch der Erde, bis etwa 1,8 m lang."),
    ("Olm", "grottenolm", "Grottenolm", "Proteus anguinus", "Höhlen im Dinarischen Karst (Slowenien, Kroatien, Bosnien, Italien)", "Blinder Höhlenbewohner, der jahrelang ohne Nahrung auskommen kann."),
    ("Alpine_salamander", "alpensalamander", "Alpensalamander", "Salamandra atra", "Alpen und Dinariden", "Bringt vollentwickelte Jungtiere zur Welt, nicht Larven."),
    ("Glass_frog", "glasfrosch", "Glasfrosch", "Centrolenidae", "Wälder Mittel- und Südamerikas", "Die Bauchhaut ist durchsichtig, man sieht das Herz."),
]

MEER_INSEKTEN = [
    ("Blobfish", "blobfisch", "Blobfisch", "Psychrolutes marcidus", "Tiefsee vor Australien und Tasmanien", "Sein Aussehen an Land entsteht durch den fehlenden Wasserdruck."),
    ("Leafy_seadragon", "fetzenfisch", "Fetzenfisch", "Phycodurus eques", "Küsten Südaustraliens", "Ein Seepferdchenverwandter, der wie Tang aussieht."),
    ("Glaucus_atlanticus", "blauer-drache", "Blauer Drache", "Glaucus atlanticus", "Warme Meere weltweit", "Eine Nacktschnecke, die kopfüber an der Wasseroberfläche treibt."),
    ("Goblin_shark", "koboldhai", "Koboldhai", "Mitsukurina owstoni", "Tiefsee weltweit", "Kann den Kiefer blitzschnell nach vorn schnellen."),
    ("Ocean_sunfish", "mondfisch", "Mondfisch", "Mola mola", "Weltweit in gemässigten und tropischen Meeren", "Der schwerste Knochenfisch der Welt."),
    ("Mantis_shrimp", "fangschreckenkrebs", "Fangschreckenkrebs", "Stomatopoda", "Flachwasser des Indopazifiks", "Schlägt so schnell zu, dass das Wasser kocht und Glas zerbrechen kann."),
    ("Atlas_moth", "atlasspinner", "Atlasspinner", "Attacus atlas", "Wälder Südostasiens", "Einer der grössten Schmetterlinge der Welt; die Falter fressen nicht."),
    ("Hercules_beetle", "herkuleskaefer", "Herkuleskäfer", "Dynastes hercules", "Regenwälder Mittel- und Südamerikas", "Männchen tragen ein gewaltiges Horn."),
]

SECTIONS = {
    "Säugetiere": SAEUGETIERE, "Vögel": VOEGEL, "Reptilien und Amphibien": REPTILIEN,
    "Meer und Insekten": MEER_INSEKTEN,
}
