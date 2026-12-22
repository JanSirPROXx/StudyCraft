"""Deck „Das Periodensystem“: alle 118 Elemente. Vorne eine Kachel mit Symbol und Platz in der Tabelle, hinten Name und Besonderheit."""
import os

from gen_thumbnails import BOLD, font
from PIL import Image, ImageDraw

DECK_ID = "periodensystem"
ORDER = 42
META = dict(
    title="Das Periodensystem",
    subtitle="Alle 118 Elemente und wo sie dir begegnen",
    description="Alle 118 chemischen Elemente: Vorne siehst du Symbol, Ordnungszahl und den Platz in der Tabelle, hinten stehen der Name, woher er kommt und wo das Element im Alltag steckt. Dazu 15 Fragen rund um die Tabelle selbst.",
    tags=["Chemie", "Elemente", "Periodensystem", "Wissenschaft", "Lernen"],
    categories=["wissenschaft"],
    featured=True,
)
THEME = dict(top=(36, 96, 190), bottom=(16, 24, 62), accent=(255, 220, 110), banner=(8, 14, 44), glyph="Au", glyph_size=230,
             tagline="118 Elemente, vom Wasserstoff bis Oganesson", title_size=54)

NM, EG, AM, EA, UM, HM, ME, LA, AC, SS = (
    "Nichtmetalle und Halogene", "Edelgase", "Alkalimetalle", "Erdalkalimetalle", "Übergangsmetalle",
    "Halbmetalle", "Metalle", "Lanthanoide", "Actinoide", "Superschwere")
COLORS = {NM: (46, 160, 96), EG: (140, 86, 200), AM: (222, 72, 66), EA: (236, 136, 42), UM: (52, 120, 214), HM: (24, 156, 160),
          ME: (104, 122, 146), LA: (206, 82, 150), AC: (164, 70, 92), SS: (70, 74, 96)}
# Unterdeck je Elementfamilie
DECKS = {NM: "Nichtmetalle, Halogene, Edelgase", EG: "Nichtmetalle, Halogene, Edelgase", AM: "Alkali- und Erdalkalimetalle",
         EA: "Alkali- und Erdalkalimetalle", UM: "Übergangsmetalle", HM: "Halbmetalle und übrige Metalle",
         ME: "Halbmetalle und übrige Metalle", LA: "Lanthanoide und Actinoide", AC: "Lanthanoide und Actinoide",
         SS: "Superschwere Elemente"}

ELEMENTS = [
    (1, "H", "Wasserstoff", NM, "Das leichteste und häufigste Element im Universum. In der Sonne verschmilzt er zu Helium. Der Name Hydrogenium bedeutet „Wasserbildner“."),
    (2, "He", "Helium", EG, "Man entdeckte es 1868 zuerst im Sonnenlicht, erst später auf der Erde, daher der Name vom griechischen Helios, Sonne. Flüssig kühlt es die Magnete in MRT-Geräten."),
    (3, "Li", "Lithium", AM, "Das leichteste Metall, es schwimmt auf Wasser. Es steckt in Handy- und Autoakkus und hilft als Medikament bei bipolarer Störung. Der Name kommt vom griechischen Wort für Stein."),
    (4, "Be", "Beryllium", EA, "Leicht, steif und giftig. Die goldbeschichteten Spiegel des James-Webb-Teleskops bestehen daraus. Smaragde sind ein Berylliummineral."),
    (5, "B", "Bor", HM, "Macht Glas hitzefest, etwa für Auflaufformen und Laborgläser. Borcarbid ist so hart, dass es in kugelsicheren Westen steckt."),
    (6, "C", "Kohlenstoff", NM, "Als Grafit weich genug für den Bleistift, als Diamant extrem hart. Alles bekannte Leben beruht darauf, weil sich seine Atome zu langen Ketten verbinden."),
    (7, "N", "Stickstoff", NM, "Macht 78 Prozent der Luft aus. Im Namen steckt „ersticken“, weil eine Flamme darin ausgeht. Als Dünger ernährt er rund die halbe Menschheit."),
    (8, "O", "Sauerstoff", NM, "Das häufigste Element der Erdkruste, dort ist er in Gestein gebunden. In der Luft sind es 21 Prozent. Flüssiger Sauerstoff ist hellblau und magnetisch."),
    (9, "F", "Fluor", NM, "Das reaktionsfreudigste aller Elemente, sogar Wasser brennt darin. Gebunden ist es dagegen zahm: in Zahnpasta und in Teflon."),
    (10, "Ne", "Neon", EG, "Leuchtet unter Strom rotorange. Andersfarbige „Neonröhren“ enthalten oft gar kein Neon. Der Name bedeutet auf Griechisch „das Neue“."),
    (11, "Na", "Natrium", AM, "Ein weiches Metall, das im Wasser brennt, und zusammen mit Chlor trotzdem Kochsalz ergibt. In alten Strassenlampen erzeugt es das gelborange Licht."),
    (12, "Mg", "Magnesium", EA, "Sitzt in der Mitte jedes Blattgrün-Moleküls. Es brennt blendend weiss, früher nutzte man es als Blitzlicht. Laptopgehäuse enthalten es, weil es so leicht ist."),
    (13, "Al", "Aluminium", ME, "Das häufigste Metall der Erdkruste, früher trotzdem teurer als Gold. Napoleon III. soll seinen besten Gästen Alubesteck gegeben haben. Recycling spart 95 Prozent der Energie."),
    (14, "Si", "Silizium", HM, "Daraus bestehen Computerchips und Solarzellen. Gewonnen wird es aus Quarzsand. Das Silicon Valley heisst danach, nicht nach Silikon."),
    (15, "P", "Phosphor", NM, "Der Hamburger Hennig Brand entdeckte ihn 1669, als er Urin einkochte, um Gold zu machen. Der Name bedeutet „Lichtträger“, weil weisser Phosphor an der Luft leuchtet. Er steckt in der DNA und in Knochen."),
    (16, "S", "Schwefel", NM, "Gelb und an sich geruchlos: Nach faulen Eiern stinkt erst Schwefelwasserstoff. Schwefel macht Gummi elastisch und steckt in Schwarzpulver."),
    (17, "Cl", "Chlor", NM, "Ein gelbgrünes Giftgas, das im Ersten Weltkrieg als Waffe diente. In kleinen Mengen desinfiziert es Trinkwasser und Schwimmbäder. Der Name heisst „hellgrün“."),
    (18, "Ar", "Argon", EG, "Das dritthäufigste Gas der Luft, fast 1 Prozent. Es verbindet sich mit nichts, daher der Name „das Träge“. Es füllt oft die Lücke in Isolierfenstern."),
    (19, "K", "Kalium", AM, "Wichtig für Nerven und Muskeln. Ein kleiner Teil ist radioaktiv, darum strahlen Bananen und auch wir selbst ein wenig. Das Wort kommt vom arabischen Wort für Pflanzenasche."),
    (20, "Ca", "Kalzium", EA, "Macht Knochen und Zähne hart und steckt in Kalk, Kreide, Marmor und Zement. Ein Erwachsener trägt rund ein Kilogramm davon in sich."),
    (21, "Sc", "Scandium", UM, "Nach Skandinavien benannt. Mit Aluminium ergibt es sehr leichte, feste Legierungen für Flugzeuge, Velorahmen und Baseballschläger."),
    (22, "Ti", "Titan", UM, "Fest wie Stahl, aber fast halb so schwer. Der Körper verträgt es gut, darum macht man Zahnimplantate und Hüftgelenke daraus. Sein Oxid ist das weisse Pigment in Wandfarbe und Sonnencreme."),
    (23, "V", "Vanadium", UM, "Macht Werkzeugstahl zäh, auf Schraubenschlüsseln steht oft „Chrom-Vanadium“. Benannt ist es nach der nordischen Göttin Freya, die auch Vanadis heisst."),
    (24, "Cr", "Chrom", UM, "Macht Stahl rostfrei und glänzend. Der Name bedeutet „Farbe“, denn seine Verbindungen sind bunt: Spuren davon färben Rubine rot und Smaragde grün."),
    (25, "Mn", "Mangan", UM, "Steckt in Batterien und macht Stahl hart. Am Meeresgrund liegen Milliarden Tonnen Manganknollen, die in einer Million Jahren nur wenige Millimeter wachsen."),
    (26, "Fe", "Eisen", UM, "Daraus besteht der grösste Teil des Erdkerns. Im Blut bindet es den Sauerstoff. In Sternen ist beim Eisen Schluss: Weitere Fusion liefert keine Energie mehr."),
    (27, "Co", "Cobalt", UM, "Färbt Glas tiefblau. Bergleute benannten es nach Kobolden, weil das Erz wie Silber aussah, aber nur giftigen Rauch gab. Es ist der Kern von Vitamin B12."),
    (28, "Ni", "Nickel", UM, "Löst bei vielen Menschen eine Hautallergie aus. Auch hier hielten Bergleute einen Berggeist für schuld, den „Nickel“. Ein Teil des Schweizer Kleingelds ist eine Kupfer-Nickel-Legierung."),
    (29, "Cu", "Kupfer", UM, "Leitet Strom fast so gut wie Silber und ist viel billiger. Der Name kommt von der Insel Zypern. Tintenfische haben blaues Blut, weil darin Kupfer statt Eisen arbeitet."),
    (30, "Zn", "Zink", UM, "Schützt Stahl vor Rost: Es opfert sich und wird zuerst zerfressen. Mit Kupfer ergibt es Messing. Der Körper braucht es für das Immunsystem."),
    (31, "Ga", "Gallium", ME, "Schmilzt bei 30 °C, also in der Hand. Es steckt in LEDs und schnellen Ladegeräten. Benannt ist es nach Gallien, Frankreich."),
    (32, "Ge", "Germanium", HM, "Mendelejew sagte es voraus, 15 Jahre später fand man es 1886 in Freiberg in Sachsen. Aus Germanium war der erste Transistor. Für Infrarotlicht ist es durchsichtig."),
    (33, "As", "Arsen", HM, "Das klassische Mordgift, geruchlos und geschmacklos. Im 19. Jahrhundert steckte es in leuchtend grünen Tapeten und machte Bewohner krank. 1836 kam ein Nachweis, der Giftmörder überführte."),
    (34, "Se", "Selen", NM, "Nach dem Mond benannt, griechisch Selene. In winzigen Mengen lebenswichtig, in grösseren giftig. Paranüsse enthalten besonders viel davon."),
    (35, "Br", "Brom", NM, "Das einzige Nichtmetall, das bei Zimmertemperatur flüssig ist. Der Name bedeutet „Gestank“. Silberbromid machte die klassische Fotografie möglich."),
    (36, "Kr", "Krypton", EG, "Der Name heisst „das Verborgene“. Von 1960 bis 1983 war der Meter über eine Lichtwelle von Krypton festgelegt. Mit Supermans Heimatplaneten hat es nur den Namen gemeinsam."),
    (37, "Rb", "Rubidium", AM, "Entzündet sich an der Luft von selbst. Es tickt in vielen Atomuhren, auch in GPS-Satelliten. Der Name kommt von seinen dunkelroten Spektrallinien."),
    (38, "Sr", "Strontium", EA, "Färbt Feuerwerk rot. Als einziges natürliches Element heisst es nach einem britischen Ort, dem schottischen Dorf Strontian."),
    (39, "Y", "Yttrium", UM, "Eines von vier Elementen, die nach dem schwedischen Dorf Ytterby heissen. Es sorgte in Röhrenfernsehern für das Rot und steckt in weissen LEDs."),
    (40, "Zr", "Zirconium", UM, "Umhüllt den Uranbrennstoff in Kernkraftwerken, weil es Neutronen durchlässt. Als Oxid ist es der bekannteste künstliche Ersatz für Diamanten."),
    (41, "Nb", "Niob", UM, "Aus Niob und Titan sind die supraleitenden Magnete in MRT-Geräten und am CERN. Benannt ist es nach Niobe, der Tochter des Tantalos, weil es dem Tantal so ähnlich ist."),
    (42, "Mo", "Molybdän", UM, "Macht Stahl hitzefest. Sein Sulfid schmiert Lager, weil es in Schichten gleitet wie Grafit. Man hielt es lange für Bleierz, daher der Name."),
    (43, "Tc", "Technetium", UM, "Das erste künstlich hergestellte Element (1937), alle Varianten sind radioaktiv. Ärzte spritzen es millionenfach, um Knochen oder Herz sichtbar zu machen."),
    (44, "Ru", "Ruthenium", UM, "Nach dem lateinischen Namen für Russland benannt. Es härtet Platin und Palladium und speichert in hauchdünnen Schichten Daten auf Festplatten."),
    (45, "Rh", "Rhodium", UM, "Reinigt Abgase im Katalysator und war zeitweise über zehnmal so teuer wie Gold. Es glänzt auch auf Weissgold-Ringen. Der Name bezieht sich auf die rosenroten Salze."),
    (46, "Pd", "Palladium", UM, "Kann das 900-Fache seines Volumens an Wasserstoff aufsaugen. Es steckt in Katalysatoren und heisst nach dem Asteroiden Pallas."),
    (47, "Ag", "Silber", UM, "Leitet Strom und Wärme besser als jedes andere Metall. Das Symbol kommt vom lateinischen Argentum, danach heisst auch Argentinien. Silber tötet Bakterien."),
    (48, "Cd", "Cadmium", UM, "Giftig, aber als Gelb bei Malern wie Monet beliebt. In Japan vergiftete es ab etwa 1912 Reisfelder, die Krankheit hiess Itai-Itai, „Aua-aua“."),
    (49, "In", "Indium", ME, "Als durchsichtiges, leitendes Oxid auf fast jedem Touchscreen. Der Name kommt von der indigoblauen Linie in seinem Spektrum. Biegt man das weiche Metall, „schreit“ es leise."),
    (50, "Sn", "Zinn", ME, "Mit Kupfer ergibt es Bronze und gab damit einem ganzen Zeitalter den Namen. Bei Kälte kann es zu grauem Pulver zerfallen, der „Zinnpest“. Konservendosen sind damit beschichtet."),
    (51, "Sb", "Antimon", HM, "Die Ägypter schminkten sich damit die Augen. Im Mittelalter nahm man es als Brechmittel. Heute steckt es in Flammschutzmitteln und Bleibatterien."),
    (52, "Te", "Tellur", HM, "Nach der Erde benannt, lateinisch Tellus. Wer damit in Kontakt kommt, riecht wochenlang nach Knoblauch. Es steckt in Dünnschicht-Solarzellen."),
    (53, "I", "Iod", NM, "Die Schilddrüse braucht es. Die Schweiz gab es 1922 als eines der ersten Länder ins Salz, und der Kropf verschwand. Der Name heisst „veilchenfarben“, so sieht sein Dampf aus."),
    (54, "Xe", "Xenon", EG, "Leuchtet in hellen Autoscheinwerfern und treibt Ionenantriebe von Raumsonden an. Der Name bedeutet „der Fremde“. 1962 gelang damit die erste echte Edelgasverbindung."),
    (55, "Cs", "Caesium", AM, "Es definiert die Sekunde: 9 192 631 770 Schwingungen einer Caesium-Strahlung. Mit Wasser explodiert es. In der Hand würde es schmelzen, schon bei 28 °C."),
    (56, "Ba", "Barium", EA, "Färbt Feuerwerk grün. Als Kontrastmittel trinkt man vor dem Magenröntgen einen Brei aus Bariumsulfat, der ungiftig ist, weil er sich nicht löst. Der Name heisst „schwer“."),
    (57, "La", "Lanthan", LA, "Gibt einer ganzen Reihe den Namen. Es steckt in Kameralinsen und in den Akkus vieler Hybridautos. Griechisch bedeutet es „verborgen sein“."),
    (58, "Ce", "Cer", LA, "Das häufigste Metall der Seltenen Erden, häufiger als Blei. Im Feuerzeug sprühen Cer-Eisen-Funken. Benannt ist es nach dem Zwergplaneten Ceres."),
    (59, "Pr", "Praseodym", LA, "Der Name heisst „lauchgrüner Zwilling“. Es färbt Gläser gelbgrün und verstärkt zusammen mit Neodym Magnete."),
    (60, "Nd", "Neodym", LA, "Daraus sind die stärksten Dauermagnete: in Kopfhörern, Windrädern und Elektroautos. Der Name bedeutet „neuer Zwilling“, weil man es 1885 vom Praseodym trennte."),
    (61, "Pm", "Promethium", LA, "Das einzige Seltenerdmetall ohne stabile Form. In der ganzen Erdkruste gibt es davon nur rund ein halbes Kilogramm. Es heisst nach Prometheus, der den Göttern das Feuer stahl."),
    (62, "Sm", "Samarium", LA, "Das erste Element, das letztlich nach einem Menschen heisst: über das Mineral Samarskit nach einem russischen Bergbauoffizier. Seine Magnete halten grosse Hitze aus."),
    (63, "Eu", "Europium", LA, "Nach Europa benannt. Es leuchtet unter UV-Licht, und genau damit sind Euro-Banknoten gegen Fälschung geschützt."),
    (64, "Gd", "Gadolinium", LA, "Wird als Kontrastmittel bei MRT-Untersuchungen gespritzt. Etwa bei Zimmertemperatur verliert es seinen Magnetismus. Es heisst nach dem finnischen Chemiker Johan Gadolin."),
    (65, "Tb", "Terbium", LA, "Leuchtet grün in Bildschirmen und Energiesparlampen. Auch dieser Name kommt vom Dorf Ytterby in Schweden."),
    (66, "Dy", "Dysprosium", LA, "Hält Magnete in Elektromotoren auch bei Hitze stark. Der Name heisst „schwer zu bekommen“, denn die Trennung brauchte viele Anläufe."),
    (67, "Ho", "Holmium", LA, "Hat das stärkste magnetische Moment aller natürlichen Elemente. Der Name kommt von Stockholm. Mit Holmium-Lasern zertrümmert man Nierensteine."),
    (68, "Er", "Erbium", LA, "Verstärkt das Licht in Glasfaserkabeln am Meeresgrund, ohne Erbium kein schnelles Internet. Es färbt Glas rosa. Das dritte Element aus Ytterby."),
    (69, "Tm", "Thulium", LA, "Eines der seltensten stabilen Lanthanoide. Es heisst nach Thule, dem sagenhaften Land am Nordrand der Welt, und dient in tragbaren Röntgengeräten."),
    (70, "Yb", "Ytterbium", LA, "Das vierte Element aus Ytterby. Optische Uhren mit Ytterbium gehen so genau, dass sie seit dem Urknall höchstens etwa eine Sekunde falsch gegangen wären."),
    (71, "Lu", "Lutetium", LA, "Trägt den lateinischen Namen von Paris, Lutetia. Radioaktives Lutetium-177 bestrahlt bestimmte Tumoren direkt von innen."),
    (72, "Hf", "Hafnium", UM, "In Kopenhagen entdeckt und nach dessen lateinischem Namen Hafnia benannt. Es fängt Neutronen und dient in Steuerstäben. In modernen Chips isoliert es die Transistoren."),
    (73, "Ta", "Tantal", UM, "Steckt in winzigen Kondensatoren im Handy. Um das Erz Coltan wird im Kongo gekämpft. Benannt nach Tantalos, weil es in Säure liegt und nichts davon aufnehmen kann."),
    (74, "W", "Wolfram", UM, "Hat den höchsten Schmelzpunkt aller Metalle, 3422 °C, darum glühte es in alten Glühbirnen. Das Symbol passt zum Deutschen, auf Englisch heisst es „tungsten“."),
    (75, "Re", "Rhenium", UM, "Nach dem Rhein benannt. Es wurde 1925 als letztes stabiles Element entdeckt und steckt in den heissesten Teilen von Flugzeugtriebwerken."),
    (76, "Os", "Osmium", UM, "Das dichteste natürliche Element: Ein Würfel mit 10 cm Kantenlänge wiegt 22,6 kg. Der Name heisst „Geruch“, weil sein Oxid beissend riecht und giftig ist."),
    (77, "Ir", "Iridium", UM, "Eine dünne Iridiumschicht in 66 Millionen Jahre altem Gestein verriet den Asteroiden, der die Dinosaurier auslöschte. Der Name kommt von Iris, dem Regenbogen."),
    (78, "Pt", "Platin", UM, "Die Spanier nannten es abschätzig „kleines Silber“, platina. Heute reinigt es Abgase, und seine Verbindung Cisplatin hilft gegen Krebs."),
    (79, "Au", "Gold", UM, "Rostet nicht und lässt sich zu Folien schlagen, die nur etwa 0,0001 mm dick sind. Entstanden ist es unter anderem beim Zusammenstoss von Neutronensternen."),
    (80, "Hg", "Quecksilber", UM, "Das einzige Metall, das bei Zimmertemperatur flüssig ist. Eisen schwimmt darauf. Hutmacher vergifteten sich daran, daher die englische Redensart „mad as a hatter“."),
    (81, "Tl", "Thallium", ME, "Früher Rattengift, farblos und kaum zu schmecken. Agatha Christie beschrieb die Symptome so genau, dass eine Krankenschwester damit 1977 ein Kind rettete. Der Name heisst „grüner Zweig“."),
    (82, "Pb", "Blei", ME, "Schirmt Röntgenstrahlen ab. Die Römer bauten Wasserrohre daraus, vom lateinischen Plumbum kommt das englische „plumber“. Als Zusatz im Benzin vergiftete es jahrzehntelang die Luft."),
    (83, "Bi", "Bismut", ME, "Seine Kristalle schillern treppenförmig in allen Farben. Es ist ganz schwach radioaktiv, mit einer Halbwertszeit von über einer Milliarde Mal dem Alter des Universums. Es steckt in Magenmitteln."),
    (84, "Po", "Polonium", HM, "Marie Curie benannte es 1898 nach ihrer Heimat Polen. 2006 wurde der frühere russische Agent Alexander Litwinenko in London damit vergiftet."),
    (85, "At", "Astat", NM, "Das seltenste natürliche Element: In der ganzen Erdkruste gibt es zu jedem Zeitpunkt weniger als etwa 30 Gramm. Der Name heisst „unbeständig“."),
    (86, "Rn", "Radon", EG, "Ein radioaktives Gas, das aus dem Boden in Keller dringt. In der Schweiz gilt es nach dem Rauchen als zweitwichtigste Ursache für Lungenkrebs."),
    (87, "Fr", "Francium", AM, "Marguerite Perey entdeckte es 1939 in Paris, als letztes Element in der Natur. Die langlebigste Form zerfällt zur Hälfte in 22 Minuten."),
    (88, "Ra", "Radium", EA, "Marie und Pierre Curie entdeckten es 1898. Es leuchtete auf Zifferblättern. Viele Arbeiterinnen, die den Pinsel mit den Lippen spitzten, wurden schwer krank, man nannte sie „Radium Girls“."),
    (89, "Ac", "Actinium", AC, "Leuchtet im Dunkeln blau, weil seine Strahlung die Luft zum Leuchten anregt. Man testet es gegen Krebs. Der Name bedeutet „Strahl“."),
    (90, "Th", "Thorium", AC, "Nach dem Donnergott Thor benannt. Es liess früher Gaslampen hell leuchten. Reaktoren mit Thorium statt Uran werden erforscht, etwa in China und Indien."),
    (91, "Pa", "Protactinium", AC, "Sehr selten und kaum genutzt. Lise Meitner und Otto Hahn fanden 1917 seine langlebige Form. Es zerfällt zu Actinium, daher der Name."),
    (92, "U", "Uran", AC, "Das schwerste Element, das in grösseren Mengen natürlich vorkommt. Benannt 1789 nach dem kurz zuvor entdeckten Planeten Uranus. Früher färbte man damit Glas leuchtend grün."),
    (93, "Np", "Neptunium", AC, "Folgt auf Uran wie Neptun auf Uranus. Es entstand 1940 in Berkeley als erstes Element jenseits von Uran."),
    (94, "Pu", "Plutonium", AC, "Der Stoff der Bombe von Nagasaki. Es liefert Raumsonden wie Voyager und dem Rover Curiosity Strom und Wärme. Benannt nach dem damals neuen Planeten Pluto."),
    (95, "Am", "Americium", AC, "Steckt in winzigen Mengen in vielen amerikanischen Rauchmeldern. Glenn Seaborg verriet seine Entdeckung 1945 in einer Kindersendung im Radio."),
    (96, "Cm", "Curium", AC, "Nach Marie und Pierre Curie benannt. Auf Marsrovern dient es als Strahlenquelle, um Gestein zu untersuchen."),
    (97, "Bk", "Berkelium", AC, "Nach der kalifornischen Universitätsstadt Berkeley benannt, wo es 1949 entstand. Man braucht es fast nur, um noch schwerere Elemente herzustellen."),
    (98, "Cf", "Californium", AC, "Sendet von selbst sehr viele Neutronen aus, damit startet man Reaktoren und sucht Öl. Ein Gramm würde viele Millionen Franken kosten."),
    (99, "Es", "Einsteinium", AC, "1952 im Staub der ersten Wasserstoffbombe gefunden und zuerst geheim gehalten. Einstein lebte noch, als man es nach ihm benennen wollte."),
    (100, "Fm", "Fermium", AC, "Ebenfalls aus den Trümmern der ersten Wasserstoffbombe. Benannt nach Enrico Fermi, der den ersten Kernreaktor baute."),
    (101, "Md", "Mendelevium", AC, "Nach Dmitri Mendelejew, dem Vater des Periodensystems. Beim ersten Versuch 1955 entstanden nur 17 Atome. Der Name mitten im Kalten Krieg war eine Geste an die Sowjetunion."),
    (102, "No", "Nobelium", AC, "Nach Alfred Nobel benannt. Forschende aus Schweden, den USA und der Sowjetunion stritten jahrzehntelang, wer es zuerst hatte."),
    (103, "Lr", "Lawrencium", AC, "Heisst nach Ernest Lawrence, der das Zyklotron erfand, einen kreisförmigen Teilchenbeschleuniger. Damit stellte man viele neue Elemente her."),
    (104, "Rf", "Rutherfordium", SS, "Nach Ernest Rutherford, dem Entdecker des Atomkerns. Die Sowjets wollten es Kurtschatowium nennen, der Streit dauerte bis 1997."),
    (105, "Db", "Dubnium", SS, "Nach Dubna bei Moskau, wo ein grosses russisches Kernforschungszentrum steht."),
    (106, "Sg", "Seaborgium", SS, "Nach Glenn Seaborg, der an der Entdeckung von zehn Elementen beteiligt war. Er war der Erste, der noch lebte, als „sein“ Element offiziell so hiess."),
    (107, "Bh", "Bohrium", SS, "Nach Niels Bohr benannt. Es wurde 1981 in Darmstadt sicher nachgewiesen."),
    (108, "Hs", "Hassium", SS, "Nach dem Bundesland Hessen. Dort in Darmstadt wurde es 1984 erzeugt, indem man Blei mit Eisen beschoss."),
    (109, "Mt", "Meitnerium", SS, "Nach Lise Meitner, die die Kernspaltung erklärte, aber den Nobelpreis nie bekam. Es ist das einzige Element, das nur nach einer nicht mythischen Frau heisst."),
    (110, "Ds", "Darmstadtium", SS, "Nach Darmstadt, wo es 1994 entstand. Das dortige Labor GSI hat sechs Elemente entdeckt."),
    (111, "Rg", "Roentgenium", SS, "Nach Wilhelm Conrad Röntgen. Es entstand im Dezember 1994, gut 99 Jahre nach der Entdeckung der Röntgenstrahlen."),
    (112, "Cn", "Copernicium", SS, "Nach Nikolaus Kopernikus. Eigentlich sollte das Symbol Cp sein, aber das war früher für ein anderes Element im Gebrauch."),
    (113, "Nh", "Nihonium", SS, "Das erste Element, das in Asien entdeckt wurde. „Nihon“ heisst Japan. Das Team brauchte neun Jahre für drei Atome."),
    (114, "Fl", "Flerovium", SS, "Nach dem Flerow-Labor in Dubna. Es liegt nahe an der „Insel der Stabilität“, wo man länger lebende superschwere Kerne vermutet."),
    (115, "Mc", "Moscovium", SS, "Nach der Region Moskau. Ufo-Anhänger behaupteten schon vor der Entdeckung, „Element 115“ treibe fliegende Untertassen an. In Wirklichkeit zerfällt es in weniger als einer Sekunde."),
    (116, "Lv", "Livermorium", SS, "Nach dem Labor in Livermore, Kalifornien, das bei der Entdeckung mit Dubna zusammenarbeitete."),
    (117, "Ts", "Tenness", SS, "Nach dem US-Bundesstaat Tennessee. Dort wurde das Berkelium hergestellt, aus dem es 2010 in Russland entstand."),
    (118, "Og", "Oganesson", SS, "Das schwerste bekannte Element, von dem man bisher nur eine Handvoll Atome erzeugt hat. Es heisst nach Juri Oganesjan, der die Benennung selbst erlebte."),
]

FRAGEN = [
    ("Wer ordnete 1869 die Elemente so, dass er fehlende voraussagen konnte?",
     "**Dmitri Mendelejew.** Er liess in seiner Tabelle mutig Lücken. Gallium, Scandium und Germanium fand man später und ihre Eigenschaften passten verblüffend gut. Fast gleichzeitig kam auch der Deutsche Lothar Meyer auf eine ähnliche Ordnung."),
    ("Wonach sind die Elemente im Periodensystem geordnet?",
     "**Nach der Ordnungszahl, der Zahl der Protonen im Kern.** Mendelejew ordnete noch nach Gewicht und musste einige Plätze tauschen. Den wahren Grund fand Henry Moseley 1913. Er fiel zwei Jahre später mit 27 im Ersten Weltkrieg."),
    ("Was haben Elemente gemeinsam, die in derselben Spalte stehen?",
     "**Gleich viele Elektronen in der äussersten Schale, darum reagieren sie ähnlich.** Die Spalten heissen Gruppen. Ganz links explodieren fast alle mit Wasser, ganz rechts reagiert kaum eines mit etwas."),
    ("Welcher Buchstabe kommt in keinem Elementsymbol vor?",
     "**Das J.** Früher schrieb man in deutschen Büchern J für Jod, heute ist I international. Auch das Q fehlt inzwischen in allen offiziellen Symbolen."),
    ("Welche zwei Elemente sind bei Zimmertemperatur flüssig?",
     "**Quecksilber und Brom.** Gallium und Caesium schmelzen schon bei knapp 30 °C, an einem Hitzetag wären es also vier."),
    ("Welches Dorf gab gleich vier Elementen den Namen?",
     "**Ytterby in Schweden: Yttrium, Terbium, Erbium und Ytterbium.** In einer Grube auf der Insel bei Stockholm fand man 1787 ein ungewöhnlich schweres schwarzes Mineral. Aus Gestein von dort stammen noch mehr Elemente."),
    ("Aus welchen sechs Elementen besteht der menschliche Körper zu fast 99 Prozent?",
     "**Sauerstoff, Kohlenstoff, Wasserstoff, Stickstoff, Kalzium und Phosphor.** Dazu kommen Spuren von vielen anderen. Eisen hat ein Erwachsener nur rund 4 Gramm in sich, etwa so viel wie ein kleiner Nagel."),
    ("Wo sind die Elemente entstanden, aus denen wir bestehen?",
     "**Zum grössten Teil in Sternen.** Wasserstoff stammt vom Urknall. Kohlenstoff, Sauerstoff und Eisen wurden in Sternen gebacken und bei deren Tod ins All geschleudert. Wir bestehen also wörtlich aus Sternenstaub."),
    ("Warum heisst Gold im Symbol Au und Eisen Fe?",
     "**Die Symbole kommen von den lateinischen Namen Aurum und Ferrum.** Auch Silber (Argentum), Kupfer (Cuprum), Blei (Plumbum) und Zinn (Stannum) sind so abgekürzt. Eingeführt hat das System der Schwede Berzelius um 1813."),
    ("Was sind „Seltene Erden“, und sind sie wirklich selten?",
     "**17 Metalle wie Neodym und Europium, und nein, selten sind sie nicht.** Cer ist häufiger als Blei. Sie liegen nur fast nie konzentriert vor und lassen sich schwer trennen. Der grösste Teil wird in China verarbeitet."),
    ("Welche Elemente waren schon in der Antike bekannt?",
     "**Gold, Silber, Kupfer, Eisen, Zinn, Blei, Quecksilber, Schwefel und Kohlenstoff.** Als Elemente im heutigen Sinn erkannte sie aber niemand. Die Griechen glaubten an Feuer, Wasser, Luft und Erde."),
    ("Wie stellt man ein superschweres Element her?",
     "**Man beschiesst ein schweres Element mit einem leichteren, bis zwei Kerne verschmelzen.** Das klappt manchmal nur einmal in Wochen. Die neuen Atome leben oft nur Millisekunden, man erkennt sie an ihren Zerfällen."),
    ("Wie nennt man Atome desselben Elements mit verschieden vielen Neutronen?",
     "**Isotope.** Das Wort heisst „am gleichen Ort“, weil sie denselben Platz im Periodensystem haben. Chemisch sind sie fast gleich, aber manche sind radioaktiv, wie Kohlenstoff-14."),
    ("Welches Element kostet als reines Metall ein Vermögen, obwohl man es kaum je sieht, weil es nur im Reaktor entsteht?",
     "**Californium.** Weltweit entstehen pro Jahr nur Milligramm. Ein Mikrogramm kostet Dutzende Dollar, hochgerechnet auf ein Gramm wären das viele Millionen."),
    ("Was änderte sich 2016 am Periodensystem?",
     "**Die siebte Reihe wurde voll.** Nihonium, Moscovium, Tenness und Oganesson bekamen ihre Namen. Für Element 119 müsste man eine achte Reihe beginnen, Labors in Japan und Russland versuchen es bereits."),
]


def _place(z):
    """(Spalte, Zeile) in der üblichen Tabelle mit 18 Spalten."""
    if 57 <= z <= 71:
        return z - 57 + 3, 8.4
    if 89 <= z <= 103:
        return z - 89 + 3, 9.4
    for row, first, last in [(1, 1, 2), (2, 3, 10), (3, 11, 18), (4, 19, 36), (5, 37, 54), (6, 55, 86), (7, 87, 118)]:
        if first <= z <= last:
            from_end = last - z
            if row == 1:
                return (1 if z == 1 else 18), row
            if z - first < 2:
                return z - first + 1, row
            return 18 - from_end, row


def _tile(z, symbol, family, path):
    W, H = 720, 620
    img = Image.new("RGB", (W, H), (245, 247, 251))
    d = ImageDraw.Draw(img)
    color = COLORS[family]
    d.rounded_rectangle([230, 20, 490, 280], 34, fill=color)
    d.text((252, 34), str(z), font=font(BOLD, 44), fill=(255, 255, 255))
    f = font(BOLD, 130)
    d.text((360 - d.textlength(symbol, font=f) / 2, 92), symbol, font=f, fill=(255, 255, 255))
    d.text((360 - d.textlength(family, font=font(BOLD, 26)) / 2, 288), family, font=font(BOLD, 26), fill=color)
    step, left, top = 36, 37, 296
    for n, _, _, fam, _ in ELEMENTS:
        c, r = _place(n)
        x, y = left + (c - 1) * step, top + (r - 1) * 29 + 36
        if n == z:
            continue
        light = tuple(round(v + (245 - v) * 0.62) for v in COLORS[fam])
        d.rounded_rectangle([x, y, x + 32, y + 25], 5, fill=light)
    c, r = _place(z)
    x, y = left + (c - 1) * step, top + (r - 1) * 29 + 36
    d.rounded_rectangle([x - 5, y - 5, x + 37, y + 30], 8, fill=(20, 24, 40))
    d.rounded_rectangle([x - 1, y - 1, x + 33, y + 26], 5, fill=color)
    img.quantize(64).save(path, optimize=True)


CATEGORIES = {}
for _z, _s, _n, _f, _t in ELEMENTS:
    CATEGORIES.setdefault(DECKS[_f], []).append((f"{_s} ({_z}): Welches Element ist das?", f"**{_n}.** {_t}"))
CATEGORIES["Rund um die Tabelle"] = FRAGEN


def illustrate(categories, pictures):
    os.makedirs(pictures, exist_ok=True)
    for z, symbol, _, family, _ in ELEMENTS:
        _tile(z, symbol, family, os.path.join(pictures, f"element-{z:03d}.png"))
    files = {f"{s} ({z}): Welches Element ist das?": f"element-{z:03d}.png" for z, s, *_ in ELEMENTS}
    return {cat: [(q, a, files[q]) if q in files else (q, a) for q, a in cards] for cat, cards in categories.items()}
