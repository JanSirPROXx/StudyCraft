"""Deck „Weltraum“: Bilder erkennen (Planeten, Monde, Nebel, Raumfahrt) und Fragen mit Infotext.

Die Fotos stammen von NASA, ESA, ESO und Wikimedia Commons: WM_CACHE=/ein/ordner python3 -I gen_topic_decks.py weltraum
"""
import os

from wmphotos import fetch_photos

DECK_ID = "weltraum"
ORDER = 44
META = dict(
    title="Weltraum",
    subtitle="Planeten, Monde, Nebel und Raumfahrt in Bildern und Fragen",
    description="Erkennst du den Saturnmond, der aussieht wie der Todesstern? Rund 70 Bilder von NASA, ESA und ESO zeigen Planeten, Monde, Nebel, Galaxien und berühmte Missionen. Dazu gut 40 Fragen, vom Weinen in der Schwerelosigkeit bis zu Sternen aus Diamant. Zu jeder Antwort gibt es einen kurzen Infotext.",
    tags=["Weltraum", "Astronomie", "Raumfahrt", "Planeten", "Bilder"],
    categories=["wissenschaft"],
    featured=True,
)
THEME = dict(top=(44, 40, 120), bottom=(6, 8, 26), accent=(255, 214, 120), banner=(2, 4, 16), photo="weltraum-saturn.jpg",
             tagline="Planeten, Nebel und Raumfahrt", title_size=62)

# Kategorie -> (Wikipedia-Titel, Frage, Name, Text)
W, M = "Was ist das?", "Welcher Mond ist das?"
P = "Welcher Himmelskörper ist das?"
BILDER = {
    "Planeten und Zwergplaneten": [
        ("Mercury (planet)", P, "Merkur", "Der kleinste Planet, kaum grösser als unser Mond. Am Tag wird es rund 430 °C heiss, in der Nacht minus 180. In Kratern an den Polen, in die nie Sonne scheint, liegt trotzdem Eis."),
        ("Venus", P, "Venus", "Mit rund 465 °C der heisseste Planet, heisser als Merkur. Die dichte Hülle aus Kohlendioxid hält die Wärme fest. Die Sonde Venera 13 hielt 1982 am Boden gut zwei Stunden durch."),
        ("Mars", P, "Mars", "Seine Farbe kommt von Eisenoxid, also Rost. Er hat den höchsten Vulkan und einen der längsten Canyons des Sonnensystems. Sonnenuntergänge sind dort bläulich."),
        ("Jupiter", P, "Jupiter", "Er ist mehr als doppelt so schwer wie alle anderen Planeten zusammen. Eine feste Oberfläche hat er nicht. Die Streifen sind Wolkenbänder aus Ammoniak, die in entgegengesetzte Richtungen rasen."),
        ("Saturn", P, "Saturn", "Die Ringe bestehen fast nur aus Wassereis, von Staubkörnern bis zu Brocken so gross wie Häuser. Sie sind rund 280 000 km breit, aber meist nur etwa 10 Meter dick."),
        ("Uranus", P, "Uranus", "Er rollt auf der Seite um die Sonne, darum dauert die Nacht an den Polen rund 42 Jahre. Besucht hat ihn bisher nur Voyager 2, im Jahr 1986."),
        ("Neptune", P, "Neptun", "Er wurde 1846 am Schreibtisch gefunden: Man berechnete aus Bahnstörungen des Uranus, wo er sein musste. Dort toben die schnellsten Winde des Sonnensystems, über 2000 km/h."),
        ("Pluto", P, "Pluto", "Das helle „Herz“ ist eine Ebene aus gefrorenem Stickstoff. Seit 2006 gilt er als Zwergplanet. Den Namen schlug 1930 ein elfjähriges Mädchen aus Oxford vor, Venetia Burney."),
        ("Ceres (dwarf planet)", P, "Ceres", "Der grösste Körper im Asteroidengürtel und der einzige Zwergplanet im inneren Sonnensystem. Die hellen Flecken in seinen Kratern sind Salz."),
        ("Great Red Spot", "Was sieht man hier auf dem Jupiter?", "Den Grossen Roten Fleck", "Ein Wirbelsturm, grösser als die ganze Erde. Man beobachtet ihn seit mindestens 1831. Er schrumpft, und niemand weiss, ob er verschwinden wird."),
        ("Olympus Mons", "Welcher Berg auf dem Mars ist das?", "Olympus Mons", "Mit rund 22 km Höhe der grösste Vulkan des Sonnensystems, zweieinhalbmal so hoch wie der Everest. Er ist so breit wie Frankreich und so flach, dass man vom Gipfel aus seinen Fuss nicht sehen könnte."),
        ("Valles Marineris", "Wie heisst der riesige Canyon auf diesem Planeten?", "Valles Marineris", "Das Grabensystem auf dem Mars ist rund 4000 km lang und bis zu 7 km tief. Auf der Erde würde es quer durch die USA reichen. Benannt ist es nach der Sonde Mariner 9."),
        ("Saturn's hexagon", "Welche seltsame Form hat der Sturm am Nordpol des Saturn?", "Ein Sechseck", "Jede Seite ist länger als der Durchmesser der Erde. Voyager fotografierte es schon um 1980. Im Labor lässt sich so eine Form mit rotierenden Flüssigkeiten nachmachen."),
    ],
    "Monde, Kometen und Asteroiden": [
        ("Far side of the Moon", W, "Die Rückseite des Mondes", "Von der Erde aus sieht man sie nie. Sie hat kaum dunkle Ebenen, dafür viel mehr Krater. Die ersten Fotos machte 1959 die sowjetische Sonde Luna 3. Dunkel ist sie nicht: Sie hat gleich viel Tag wie die Vorderseite."),
        ("Phobos (moon)", M, "Phobos, ein Mond des Mars", "Ein kartoffelförmiger Brocken von rund 22 km. Er kommt dem Mars jedes Jahrhundert etwa 2 Meter näher und wird in einigen Dutzend Millionen Jahren zerbrechen oder abstürzen."),
        ("Io (moon)", M, "Io, ein Mond des Jupiter", "Der vulkanisch aktivste Körper des Sonnensystems, mit rund 400 aktiven Vulkanen. Jupiter knetet ihn mit seiner Schwerkraft durch und heizt ihn so auf. Die Farben kommen vom Schwefel."),
        ("Europa (moon)", M, "Europa, ein Mond des Jupiter", "Unter der rissigen Eiskruste liegt sehr wahrscheinlich ein salziger Ozean mit mehr Wasser als in allen Meeren der Erde. Darum gilt er als einer der besten Orte, um nach Leben zu suchen."),
        ("Ganymede (moon)", M, "Ganymed, ein Mond des Jupiter", "Der grösste Mond des Sonnensystems, grösser als der Planet Merkur. Als einziger Mond hat er ein eigenes Magnetfeld, sogar mit Polarlichtern."),
        ("Callisto (moon)", M, "Kallisto, ein Mond des Jupiter", "Eine der Oberflächen mit den meisten Kratern im ganzen Sonnensystem. Seit rund vier Milliarden Jahren hat sich dort kaum etwas verändert."),
        ("Titan (moon)", M, "Titan, ein Mond des Saturn", "Der einzige Mond mit dichter Atmosphäre. Dort regnet es Methan, das in Flüssen und Seen zusammenläuft. Die NASA will mit Dragonfly eine Drohne hinschicken."),
        ("Enceladus", M, "Enceladus, ein Mond des Saturn", "Nur 500 km gross und das hellste Objekt im Sonnensystem, weil sein Eis fast alles Licht zurückwirft. Am Südpol schiessen Wasserfontänen aus einem Ozean unter dem Eis ins All."),
        ("Mimas", "Welcher Saturnmond sieht aus wie der Todesstern aus „Star Wars“?", "Mimas", "Der Krater Herschel ist fast ein Drittel so breit wie der ganze Mond. Das ist Zufall: Der Film kam 1977 ins Kino, das erste Foto des Kraters machte Voyager 1 im Jahr 1980."),
        ("Iapetus (moon)", M, "Iapetus, ein Mond des Saturn", "Eine Hälfte ist schwarz wie Kohle, die andere weiss wie Schnee. Entlang des Äquators läuft ein bis zu 20 km hoher Bergkamm, der ihn wie eine Walnuss aussehen lässt."),
        ("Hyperion (moon)", "Welcher Saturnmond sieht aus wie ein Schwamm?", "Hyperion", "Er ist so locker aufgebaut, dass fast die Hälfte aus Hohlraum besteht. Er taumelt chaotisch: Wie lange dort der nächste Tag dauert, lässt sich nicht vorhersagen."),
        ("Miranda (moon)", M, "Miranda, ein Mond des Uranus", "Sieht aus, als hätte man ihn aus Stücken zusammengeklebt. Dort steht eine der höchsten Klippen des Sonnensystems, Verona Rupes. Ein Sturz hinunter würde wegen der schwachen Schwerkraft rund zehn Minuten dauern."),
        ("Triton (moon)", M, "Triton, ein Mond des Neptun", "Der einzige grosse Mond, der falsch herum um seinen Planeten kreist. Wahrscheinlich wurde er eingefangen. Mit rund minus 235 °C ist er einer der kältesten bekannten Orte im Sonnensystem, trotzdem gibt es Geysire."),
        ("Charon (moon)", M, "Charon, ein Mond des Pluto", "Er ist halb so gross wie Pluto. Beide drehen sich um einen Punkt, der zwischen ihnen im leeren Raum liegt, und zeigen sich immer dieselbe Seite. Der rote Fleck am Pol heisst inoffiziell Mordor."),
        ("67P/Churyumov–Gerasimenko", "Auf welchem Kometen in Form einer Badeente landete 2014 eine Sonde?", "67P/Tschurjumow-Gerassimenko", "Die ESA-Sonde Rosetta setzte dort den Lander Philae ab. Er prallte zweimal ab und blieb im Schatten liegen. Das Berner Instrument ROSINA „roch“ am Kometen faule Eier und Pferdestall."),
        ("Comet Hale–Bopp", "Welcher Komet war 1997 monatelang von blossem Auge zu sehen?", "Hale-Bopp", "Rund 18 Monate lang war er sichtbar, länger als jeder bekannte vor ihm. Er hat zwei Schweife: einen weisslichen aus Staub und einen blauen aus Gas. Zurück kommt er erst um das Jahr 4385."),
        ("486958 Arrokoth", "Was ist das für ein „Schneemann“ am Rand des Sonnensystems?", "Arrokoth", "Das am weitesten entfernte Objekt, das je eine Sonde aus der Nähe besucht hat. New Horizons flog am Neujahrstag 2019 vorbei. Zwei Brocken haben sich dort sanft berührt und sind aneinander kleben geblieben."),
        ("Barringer Crater", "Was schuf dieses Loch in der Wüste von Arizona?", "Ein Meteorit: der Barringer-Krater", "Vor rund 50 000 Jahren schlug dort ein Eisenbrocken von etwa 50 Metern ein. Das Loch ist 1,2 km breit. Astronauten der Apollo-Missionen übten darin für den Mond."),
    ],
    "Nebel, Sterne und Galaxien": [
        ("Crab Nebula", W, "Der Krebsnebel", "Überrest eines Sterns, dessen Explosion man in China im Jahr 1054 am Himmel sah, sogar am Tag. In der Mitte dreht sich ein Neutronenstern rund 30-mal pro Sekunde."),
        ("Horsehead Nebula", W, "Der Pferdekopfnebel", "Eine dunkle Staubwolke im Sternbild Orion, die das Licht dahinter verdeckt. Entdeckt hat sie 1888 Williamina Fleming, die vorher Haushälterin des Sternwartendirektors war."),
        ("Orion Nebula", W, "Der Orionnebel", "Eine Sternenfabrik, rund 1300 Lichtjahre weit weg. Man sieht ihn von blossem Auge als verschwommenen Fleck im Schwert des Orion. Tausende junge Sterne entstehen gerade dort."),
        ("Pillars of Creation", W, "Die „Säulen der Schöpfung“", "Säulen aus Gas und Staub im Adlernebel, mehrere Lichtjahre hoch. Das Foto von Hubble aus dem Jahr 1995 wurde weltberühmt. In den Spitzen entstehen neue Sterne."),
        ("Ring Nebula", W, "Der Ringnebel", "Die abgestossene Hülle eines sterbenden Sterns, der einmal etwa so war wie unsere Sonne. Auch sie wird in rund fünf Milliarden Jahren so ähnlich enden."),
        ("Helix Nebula", "Welcher Nebel hat den Spitznamen „Auge Gottes“?", "Der Helixnebel", "Mit rund 650 Lichtjahren einer der nächsten planetarischen Nebel. Mit Planeten haben diese Nebel nichts zu tun: Sie sahen in alten Fernrohren nur rund aus wie Planeten."),
        ("Andromeda Galaxy", W, "Die Andromedagalaxie", "Das Fernste, was man leicht von blossem Auge sieht. Ihr Licht war rund 2,5 Millionen Jahre unterwegs. Am Himmel wäre sie sechsmal so breit wie der Vollmond, wenn sie heller wäre."),
        ("Sombrero Galaxy", W, "Die Sombrerogalaxie", "Von der Seite gesehen erinnert sie mit ihrem dunklen Staubrand an einen mexikanischen Hut. In der Mitte sitzt ein Schwarzes Loch mit rund einer Milliarde Sonnenmassen."),
        ("Whirlpool Galaxy", W, "Die Whirlpool-Galaxie", "An ihr erkannte Lord Rosse 1845 zum ersten Mal die Spiralform einer Galaxie. Sie zerrt an einer kleineren Begleiterin, die an einem Arm zu hängen scheint."),
        ("Antennae Galaxies", "Was passiert auf diesem Bild?", "Zwei Galaxien stossen zusammen: die Antennengalaxien", "Dabei prallen kaum Sterne aufeinander, denn dazwischen ist sehr viel Platz. Aber die Gaswolken werden zusammengedrückt, und neue Sterne entstehen massenhaft."),
        ("Cartwheel Galaxy", W, "Die Wagenradgalaxie", "Eine kleinere Galaxie flog mitten durch sie hindurch. Wie bei einem Stein im Teich breitet sich seither eine ringförmige Welle aus, in der neue Sterne entstehen."),
        ("Pleiades", "Welcher Sternhaufen ist das?", "Die Plejaden, das Siebengestirn", "Über 1000 Sterne, von blossem Auge sieht man meist sechs. Die Himmelsscheibe von Nebra zeigt sie schon vor 3600 Jahren. Auf Japanisch heissen sie Subaru, daher das Logo der Automarke."),
        ("Hubble Ultra-Deep Field", "Was sind die fast 10 000 Lichtpunkte auf diesem Bild?", "Lauter Galaxien: das Hubble Ultra Deep Field", "Hubble schaute 2003 und 2004 über elf Tage lang auf ein fast leeres Stück Himmel, kleiner als ein Sandkorn am ausgestreckten Arm."),
        ("Sagittarius A*", "Was zeigt dieses unscharfe Bild?", "Sagittarius A*, das Schwarze Loch im Zentrum der Milchstrasse", "Es ist so schwer wie rund vier Millionen Sonnen. Man sieht nicht das Loch, sondern heisses Gas darum herum. Für das Bild schaltete man 2017 Radioteleskope auf der halben Welt zusammen."),
        ("Eta Carinae", "Welcher Riesenstern steckt in dieser Doppelwolke?", "Eta Carinae", "1843 wurde er plötzlich zum zweithellsten Stern am Himmel und stiess diese Wolken aus. Er könnte schon bald als Supernova explodieren, astronomisch gesehen: morgen oder in ein paar Hunderttausend Jahren."),
        ("Solar prominence", "Was ist das für ein Bogen an der Sonne?", "Eine Protuberanz", "Heisses Gas, das von Magnetfeldern gehalten wird. Viele Bögen sind um ein Vielfaches grösser als die Erde. Reissen sie ab, kann das bei uns Polarlichter auslösen."),
        ("Solar eclipse", "Was leuchtet bei einer totalen Sonnenfinsternis um den schwarzen Mond?", "Die Korona", "Die äusserste Hülle der Sonne, über eine Million Grad heiss und damit viel heisser als die Oberfläche. Warum, ist bis heute nicht ganz geklärt. Dass der Mond die Sonne so genau abdeckt, ist Zufall."),
    ],
    "Raumfahrt": [
        ("Sputnik 1", W, "Sputnik 1", "Der erste Satellit der Geschichte, 1957 von der Sowjetunion gestartet. Er wog 84 kg, funkte drei Wochen lang Piepstöne und verglühte nach drei Monaten."),
        ("Laika", "Wer war dieses berühmte Tier?", "Laika, das erste Lebewesen in einer Erdumlaufbahn", "Die Strassenhündin aus Moskau flog 1957 mit Sputnik 2. Eine Rückkehr war nie geplant. Erst 2002 wurde bekannt, dass sie schon nach wenigen Stunden an Überhitzung starb."),
        ("Earthrise", "Welches berühmte Foto ist das?", "„Earthrise“, Erdaufgang", "Bill Anders machte es an Heiligabend 1968 beim Flug von Apollo 8 um den Mond. Er sagte später, sie seien gekommen, um den Mond zu erkunden, und hätten die Erde entdeckt."),
        ("The Blue Marble", "Welche Crew machte 1972 dieses Foto der Erde?", "Apollo 17: „Blue Marble“, die blaue Murmel", "Eines der meistverbreiteten Fotos der Geschichte. Im Original lag Süden oben, für die Veröffentlichung drehte die NASA es um."),
        ("Pale Blue Dot", "Was ist der winzige helle Punkt im Lichtstreifen?", "Die Erde: „Pale Blue Dot“", "Voyager 1 fotografierte sie 1990 aus rund 6 Milliarden Kilometern. Der Astronom Carl Sagan hatte die NASA dazu überredet. Danach schaltete man die Kamera für immer ab."),
        ("Saturn V", "Welche Rakete brachte Menschen zum Mond?", "Die Saturn V", "110 Meter hoch, beim Start rund 3000 Tonnen schwer. Sie flog 13-mal, ohne je eine Besatzung zu verlieren. Die erste Stufe verbrannte etwa 13 Tonnen Treibstoff pro Sekunde."),
        ("Apollo Lunar Module", W, "Die Mondlandefähre der Apollo-Missionen", "Sie flog nur im All und brauchte darum weder Form noch Sitze, die Astronauten standen. Ihre Wände waren stellenweise so dünn wie ein paar Lagen Alufolie."),
        ("Lunar Roving Vehicle", "Womit fuhren die letzten drei Apollo-Crews über den Mond?", "Mit dem Mondauto, dem Lunar Roving Vehicle", "Zusammenklappbar, elektrisch, mit Rädern aus Drahtgeflecht. Bei Apollo 17 brach ein Kotflügel ab und wurde mit Landkarten und Klebeband geflickt. Die drei Autos stehen noch dort."),
        ("Skylab", W, "Skylab, die erste Raumstation der USA", "Von 1973 bis 1974 bewohnt. 1979 stürzte sie ab, und Trümmer fielen auf Westaustralien. Eine Gemeinde dort schickte der NASA eine Busse von 400 Dollar wegen Abfallentsorgung."),
        ("Space Shuttle", W, "Das Space Shuttle", "Das erste wiederverwendbare Raumschiff, im Einsatz von 1981 bis 2011. Zwei der fünf Raumfähren verunglückten: Challenger 1986 und Columbia 2003."),
        ("Mir", "Welche Raumstation war das?", "Die russische Mir", "Von 1986 bis 2001 im All. Waleri Poljakow blieb dort 437 Tage am Stück, das ist bis heute Rekord. Ein Kosmonaut startete als Sowjetbürger und landete in einem Land, das es vorher nicht gab."),
        ("International Space Station", W, "Die Internationale Raumstation ISS", "So gross wie ein Fussballfeld. Sie umrundet die Erde in rund 90 Minuten, die Crew sieht also 16 Sonnenaufgänge am Tag. Bei klarem Himmel sieht man sie von blossem Auge."),
        ("Tiangong space station", "Welches Land betreibt diese Raumstation?", "China: Tiangong, der „Himmelspalast“", "Seit 2021 ist sie bewohnt. Ein US-Gesetz verbietet der NASA die Zusammenarbeit mit China fast ganz, darum baute das Land seine eigene."),
        ("Hubble Space Telescope", W, "Das Weltraumteleskop Hubble", "Seit 1990 im All. Zuerst waren die Bilder unscharf, weil der Spiegel am Rand um zwei tausendstel Millimeter falsch geschliffen war. 1993 bekam es bei einem Weltraumspaziergang eine Art Brille."),
        ("James Webb Space Telescope", W, "Das James-Webb-Weltraumteleskop", "Der Spiegel aus 18 vergoldeten Sechsecken ist 6,5 Meter breit. Er flog zusammengefaltet ins All. Ein Sonnenschild so gross wie ein Tennisplatz hält ihn auf unter minus 220 °C."),
        ("Cassini–Huygens", "Welche Sonde kreiste 13 Jahre lang um den Saturn?", "Cassini", "2017 liess man sie absichtlich im Saturn verglühen. Sie sollte auf keinen Fall die Monde Enceladus oder Titan mit Keimen von der Erde verschmutzen."),
        ("Voyager Golden Record", W, "Die goldene Schallplatte der Voyager-Sonden", "Eine Botschaft an Ausserirdische mit Musik, Grüssen und Bildern. Auf der Hülle steht, wie man sie abspielt. Sie könnte eine Milliarde Jahre überdauern."),
        ("Curiosity (rover)", "Wer macht hier ein Selfie?", "Der Marsrover Curiosity", "Er ist so gross wie ein Kleinwagen und seit 2012 unterwegs. Das Bild ist aus vielen Aufnahmen zusammengesetzt, darum sieht man den Arm mit der Kamera nicht. Zum ersten Geburtstag summte er sich selbst ein Ständchen."),
        ("Ingenuity (helicopter)", "Was flog 2021 als Erstes mit einem Motor auf einem anderen Planeten?", "Der Mini-Helikopter Ingenuity", "Geplant waren fünf Flüge, es wurden 72. Die Marsluft ist rund 100-mal dünner als unsere. An Bord war ein briefmarkengrosses Stück Stoff vom Flugzeug der Brüder Wright."),
        ("Starship (rocket)", "Welche Rakete ist die grösste, die je geflogen ist?", "Starship von SpaceX", "Über 120 Meter hoch und beim Start mehr als doppelt so stark wie die Saturn V. 2024 fing der Startturm die zurückkehrende erste Stufe zum ersten Mal mit zwei Greifarmen auf."),
        ("Very Large Telescope", "Wo stehen diese Teleskope?", "In der Atacamawüste in Chile: das Very Large Telescope", "Auf dem Paranal ist die Luft besonders trocken und klar. Die vier grossen Spiegel messen je 8,2 Meter. Das Hotel der Forschenden diente im Bond-Film „Ein Quantum Trost“ als Schurkenversteck."),
    ],
}
FRAGEN = {
    "Leben im All": [
        ("Wie gehen Astronauten im All auf die Toilette?",
         "**Mit Luftsog statt Wasser.** Ein Schlauch mit Trichter saugt den Urin ab, den man auf der ISS zu Trinkwasser aufbereitet. Feste Abfälle kommen in einen Behälter und verglühen später mit einem Frachter in der Atmosphäre."),
        ("Was würde mit dir passieren, wenn du ohne Anzug im All wärst?",
         "**Du würdest nach rund 10 bis 15 Sekunden ohnmächtig, aber nicht platzen und nicht sofort gefrieren.** Wasser auf der Zunge würde kochen. Nach etwa ein bis zwei Minuten käme jede Hilfe zu spät."),
        ("Warum werden Astronauten im All ein paar Zentimeter grösser?",
         "**Weil die Schwerkraft die Wirbelsäule nicht mehr zusammendrückt.** Sie dehnt sich um bis zu 3 Prozent. Zurück auf der Erde ist nach einiger Zeit alles wieder wie vorher, oft begleitet von Rückenweh."),
        ("Warum trainieren Astronauten auf der ISS rund zwei Stunden am Tag?",
         "**Weil ohne Belastung Muskeln und Knochen schwinden.** Pro Monat geht sonst etwa 1 Prozent der Knochenmasse in Hüfte und Wirbelsäule verloren. Auf dem Laufband werden sie mit Gurten festgezogen."),
        ("Welches Essen ist im Weltall unbeliebt, weil es gefährlich krümelt?",
         "**Brot.** Krümel schweben in Augen und Geräte. Darum isst man Tortillas. 1965 schmuggelte John Young ein Sandwich in die Gemini-Kapsel, darüber wurde sogar im US-Kongress geredet."),
        ("Was riechen Astronauten nach einem Weltraumspaziergang an ihren Anzügen?",
         "**Etwas Verbranntes: Schweisselektroden, heisses Metall oder angebranntes Steak.** Vermutlich reagiert atomarer Sauerstoff, der am Anzug hängt, in der Schleuse mit der Luft."),
        ("Kann man im All weinen?",
         "**Ja, aber die Tränen fliessen nicht.** Sie sammeln sich als Wasserball am Auge, bis man sie wegwischt. Der Astronaut Chris Hadfield hat es in einem Video gezeigt."),
        ("Was reparierte der Schweizer Claude Nicollier im Weltall?",
         "**Das Hubble-Teleskop, gleich zweimal.** 1993 steuerte er den Roboterarm des Space Shuttles, 1999 stieg er selber aus und arbeitete über acht Stunden draussen. Insgesamt flog er viermal ins All."),
        ("Was sind die grössten Gefahren bei einem Flug zum Mars?",
         "**Strahlung, Knochenschwund und die lange Zeit ohne Hilfe.** Hin und zurück dauert es zwei bis drei Jahre. Ein Funkspruch braucht bis zu 22 Minuten für einen Weg, ein Gespräch ist unmöglich."),
    ],
    "Sonne und Planeten": [
        ("Wie lange braucht das Licht aus dem Kern der Sonne bis zu ihrer Oberfläche?",
         "**Zehntausende bis über 100 000 Jahre.** Es wird ständig verschluckt und wieder ausgesandt. Danach sind es nur noch gut 8 Minuten bis zu uns. Das Sonnenlicht von heute ist also älter als jede Zivilisation."),
        ("Warum wird es im Sommer wärmer, obwohl die Erde dann am weitesten von der Sonne weg ist?",
         "**Weil die Erdachse um 23,4 Grad schief steht.** Im Sommer fällt die Sonne steiler auf uns und scheint länger. Der Abstand ändert sich nur um rund 3 Prozent. Anfang Juli ist er am grössten."),
        ("Auf welchem Planeten geht die Sonne im Westen auf?",
         "**Auf der Venus, sie dreht sich verkehrt herum.** Auch Uranus dreht sich rückwärts, wenn man ihn so misst. Vielleicht hat ein gewaltiger Zusammenstoss die Venus gekippt, vielleicht bremste ihre dicke Atmosphäre sie."),
        ("Wo könnte es Diamanten regnen?",
         "**Im Innern von Neptun und Uranus.** Dort presst der Druck Kohlenstoff aus Methan zusammen. In Laborversuchen mit starken Lasern sind so winzige Nanodiamanten entstanden."),
        ("Welcher Planet würde in einer genug grossen Badewanne schwimmen?",
         "**Saturn.** Seine mittlere Dichte beträgt nur rund 0,7 Gramm pro Kubikzentimeter, weniger als Wasser. In der Praxis würde er natürlich auseinanderfallen."),
        ("Warum ist Pluto kein Planet mehr?",
         "**Weil er seine Bahn nicht freigeräumt hat.** Dort draussen im Kuipergürtel kreisen viele ähnliche Brocken. Als man 2005 Eris fand, die sogar schwerer ist, musste man sich entscheiden. 2006 stimmte die Internationale Astronomische Union ab."),
        ("Warum sehen wir immer dieselbe Seite des Mondes?",
         "**Weil er sich genau einmal um sich dreht, während er die Erde umrundet.** Die Schwerkraft der Erde hat ihn über lange Zeit so abgebremst. Im Gegenzug bremst er auch uns: Die Tage werden pro Jahrhundert rund 2 Millisekunden länger."),
        ("Was ist eine Sternschnuppe?",
         "**Meist ein Staubkorn, das mit bis zu 70 km pro Sekunde in die Luft rast.** Es ist oft kleiner als eine Erbse. Das Leuchten kommt von der erhitzten Luft. Die Perseiden im August stammen von einem Kometen."),
        ("Warum gibt es auf dem Mond noch Fussabdrücke von 1969?",
         "**Weil es dort weder Wind noch Regen gibt.** Nur winzige Meteoriten tragen den Staub ab. Die Spuren könnten Millionen Jahre halten. Die Flagge von Apollo 11 ist allerdings beim Abflug umgefallen."),
        ("Welche Mission flog als erste mit Menschen um den Mond?",
         "**Apollo 8 im Dezember 1968, mit Frank Borman, Jim Lovell und Bill Anders.** Vorher hatte noch nie jemand die Rückseite mit eigenen Augen gesehen."),
    ],
    "Sterne und Kosmos": [
        ("Woran erkennt man, welcher Stern heisser ist?",
         "**An der Farbe: Blaue sind heisser als rote.** Das ist umgekehrt wie beim Wasserhahn. Rote Sterne haben rund 3000 Grad an der Oberfläche, blaue über 10 000. Unsere Sonne ist eigentlich weiss."),
        ("Warum funkeln Sterne, Planeten aber kaum?",
         "**Weil die Luft flimmert und Sterne nur winzige Punkte sind.** Jeder kleine Luftwirbel lenkt ihr Licht ab. Planeten sind näher und erscheinen als Scheibchen, dort gleicht es sich aus."),
        ("Siehst du am Himmel die Gegenwart?",
         "**Nein, immer die Vergangenheit.** Das Licht des Polarsterns ist seit über 400 Jahren unterwegs. Dass die meisten sichtbaren Sterne längst erloschen sind, stimmt aber nicht: Fast alle gibt es noch."),
        ("Was ist ein Pulsar?",
         "**Ein rotierender Neutronenstern, der wie ein Leuchtturm blinkt.** Jocelyn Bell entdeckte den ersten 1967 als Doktorandin. Weil das Signal so regelmässig war, nannte man es im Scherz LGM-1, „kleine grüne Männchen“. Den Nobelpreis bekam ihr Chef."),
        ("Was passiert, wenn man in ein Schwarzes Loch fällt?",
         "**Man wird in die Länge gezogen, Fachleute nennen das „Spaghettisierung“.** An den Füssen zieht es viel stärker als am Kopf. Bei sehr grossen Schwarzen Löchern würde man den Rand sogar überqueren, ohne es gleich zu merken."),
        ("Was ist ein Stern aus Diamant?",
         "**Ein ausgekühlter Weisser Zwerg, dessen Kohlenstoff kristallisiert ist.** Einen davon im Sternbild Zentaur nannte man nach dem Beatles-Lied „Lucy“. Er ist kleiner als die Erde, aber etwas schwerer als die Sonne."),
        ("Wie findet man Planeten um fremde Sterne, die man gar nicht sieht?",
         "**Meist am Schatten: Zieht der Planet vor dem Stern durch, wird dieser ein bisschen dunkler.** Andere verraten sich, weil sie ihren Stern leicht hin und her ziehen. So fanden Mayor und Queloz 1995 den ersten bei einem sonnenähnlichen Stern."),
        ("Was war das „Wow!-Signal“?",
         "**Ein starkes Radiosignal aus dem All, das 1977 genau 72 Sekunden lang empfangen wurde.** Der Astronom Jerry Ehman schrieb „Wow!“ an den Rand. Es kam nie wieder, und niemand weiss sicher, was es war."),
        ("Wie heissen die Galaxie, der Arm und die Gegend, in der wir wohnen?",
         "**Milchstrasse, Orionarm, rund 26 000 Lichtjahre vom Zentrum.** Wir sitzen also etwa auf halbem Weg nach draussen in einem kleineren Seitenarm."),
        ("Wie viele Sternbilder durchläuft die Sonne im Laufe eines Jahres wirklich?",
         "**13 statt 12.** Zwischen Skorpion und Schütze liegt der Schlangenträger. Ausserdem hat sich der Himmel seit der Antike verschoben: Wer laut Horoskop Widder ist, wurde meist geboren, als die Sonne in den Fischen stand."),
        ("Wie hört sich der Weltraum an?",
         "**Man hört nichts, denn Schall braucht Luft oder einen anderen Stoff.** Weltraumgeräusche im Internet sind umgerechnete Radiowellen. Im dünnen Gas grosser Galaxienhaufen gibt es aber Druckwellen, 57 Oktaven unter dem mittleren C."),
    ],
    "Missionen und Pannen": [
        ("Warum verlor die NASA 1999 den Mars Climate Orbiter?",
         "**Ein Team rechnete in amerikanischen, das andere in metrischen Einheiten.** Die Sonde kam dem Mars viel zu nahe und verglühte. Der Schaden: über 125 Millionen Dollar allein für die Sonde."),
        ("Was stellte Elon Musk 2018 als Testladung in eine Rakete?",
         "**Seinen eigenen roten Tesla Roadster, mit einer Puppe am Steuer.** Er kreist seither um die Sonne, bis über die Marsbahn hinaus. 2025 hielt man ihn kurz für einen neuen Asteroiden."),
        ("Welcher Sport wurde 1971 auf dem Mond betrieben?",
         "**Golf.** Alan Shepard hatte einen Schlägerkopf hineingeschmuggelt und schlug zwei Bälle. „Meilenweit“, behauptete er. Spätere Analysen ergaben für den zweiten nur etwa 37 Meter."),
        ("Wer liess als einziger Mensch seine Asche auf dem Mond bestatten?",
         "**Eugene Shoemaker.** Der Geologe hatte Astronauten ausgebildet und durfte aus Gesundheitsgründen selber nie fliegen. 1998 nahm die Sonde Lunar Prospector einen Teil seiner Asche mit."),
        ("Wie viele Trümmerteile kreisen um die Erde?",
         "**Über eine Million, die grösser als ein Zentimeter sind.** Rund 40 000 grössere Objekte werden verfolgt. Bei 28 000 km/h kann schon eine Schraube einen Satelliten zerstören. Ein Lausanner Startup entwickelt einen Aufräumsatelliten."),
        ("Wie beschleunigt man eine Sonde ohne Treibstoff?",
         "**Mit Schwung von einem Planeten.** Sie fliegt nah vorbei, und seine Schwerkraft reisst sie auf seiner Bahn mit. Der Planet wird dabei unmessbar langsamer. Voyager 2 nutzte so Jupiter, Saturn und Uranus."),
        ("Welches von Menschen gebaute Objekt ist das schnellste?",
         "**Die Parker Solar Probe, mit rund 690 000 km/h.** An Weihnachten 2024 flog sie nur 6,1 Millionen Kilometer an der Sonnenoberfläche vorbei. So wäre man in knapp anderthalb Minuten von Zürich in Sydney."),
        ("Was geschah, als 1969 ein Blitz in die startende Apollo 12 einschlug?",
         "**Die Anzeigen fielen aus, doch der Ingenieur John Aaron wusste die Lösung: „SCE auf AUX“.** Kaum jemand kannte diesen Schalter. Alan Bean fand ihn, und die Mission konnte weitergehen."),
        ("Welche Nation landete 2023 als erste nahe am Südpol des Mondes?",
         "**Indien, mit Chandrayaan-3.** Dort vermutet man in ewig dunklen Kratern Wassereis. Nur Tage vorher war eine russische Sonde beim Versuch abgestürzt. Die Mission kostete weniger als mancher Hollywoodfilm."),
        ("Wie schützt man die Erde vor einem Asteroiden, der auf sie zufliegt?",
         "**Am besten früh anstossen.** 2022 rammte die Sonde DART einen kleinen Asteroiden und verkürzte seine Umlaufzeit um 32 Minuten. Je früher man stösst, desto weniger Ablenkung braucht es."),
        ("Welche geheime Botschaft steckte im Fallschirm des Marsrovers Perseverance?",
         "**„Dare mighty things“, als Muster aus farbigen Feldern.** Auf Deutsch etwa: Wagt Grosses. Fans knackten ihn 2021 innerhalb von Stunden. Dazu kamen die Koordinaten des Labors in Kalifornien."),
    ],
}

CATEGORIES = {c: [(q, f"**{n}.** {t}") for _, q, n, t in cards] for c, cards in BILDER.items()}
CATEGORIES.update(FRAGEN)


# Von Hand gewählte Dateien oder Ausschnitte (links, oben, rechts, unten als Anteile)
PICKS = {
    "Solar prominence": dict(file="Giant prominence on the sun erupted.jpg"),
    "Pale Blue Dot": dict(crop=(0.5, 0.36, 1.0, 0.74)),
}


def illustrate(categories, pictures):
    entries = []
    for cards in BILDER.values():
        for title, _, name, text in cards:
            slug = "".join(c if c.isalnum() and c.isascii() else "-" for c in title.lower()).strip("-")
            entries.append(dict(title=title, slug=slug, name=name, key=f"**{name}.** {text}", **PICKS.get(title, {})))
    kept, skipped = fetch_photos(entries, pictures, "weltraum", max_side=800, log=lambda *_: None)
    assert not skipped, skipped
    by_answer = {e["key"]: e for e in kept}
    with open(os.path.join(pictures, "..", "Bildnachweise.md"), "w", encoding="utf-8") as f:
        f.write("Bilder von Wikimedia Commons (gemeinfrei oder Creative Commons), verkleinert:\n\n")
        f.writelines(f"- {e['name']}: {e['source']} ({e['lic']}{', ' + e['artist'] if e['artist'] else ''})\n" for e in kept)
    result = {}
    for cat, cards in categories.items():
        result[cat] = []
        for q, a in cards:
            e = by_answer.get(a)
            result[cat].append((q, f"{a}\n\n_{e['credit']}_", e["photo"]) if e else (q, a))
    return result
