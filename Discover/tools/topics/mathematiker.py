"""Deck „Köpfe der Mathematik“: Porträts erkennen und raten, wer was entdeckt hat.

Die Fragen nennen den Namen nie, sonst wäre es zu einfach. Porträts von Wikimedia Commons:
WM_CACHE=/ein/ordner python3 -I gen_topic_decks.py mathematiker
"""
import os

from wmphotos import fetch_photos

DECK_ID = "mathematiker"
ORDER = 47
META = dict(
    title="Köpfe der Mathematik",
    subtitle="Wer ist das, und wer hat's entdeckt?",
    description="Von Pythagoras bis Terence Tao: Erkennst du die Gesichter? Dazu Fragen, wer was bewiesen, erfunden oder zuerst aufgeschrieben hat, vom Gleichheitszeichen bis zur Kachel, die sich nie wiederholt. Der Name steht nie in der Frage, zu jeder Antwort gibt es die Geschichte dazu.",
    tags=["Mathematik", "Personen", "Porträts", "Geschichte", "Bilder"],
    categories=["wissenschaft", "menschen"],
    featured=True,
)
GEORGIA = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
THEME = dict(top=(24, 116, 128), bottom=(10, 30, 52), accent=(255, 222, 130), banner=(6, 20, 32), glyph="π", glyph_size=250,
             glyph_font=GEORGIA, tagline="Gesichter, Beweise und Geschichten", title_size=48)

# (Wikipedia-Titel, Name mit Lebensdaten, Text)
PORTRAITS = [
    ("Pythagoras", "Pythagoras (um 570 bis nach 510 v. Chr.)", "Gründete in Süditalien eine Gemeinschaft mit strengen Regeln, unter anderem gegen das Essen von Bohnen. Den Satz über rechtwinklige Dreiecke kannten die Babylonier schon über tausend Jahre früher."),
    ("Euclid", "Euklid (um 300 v. Chr.)", "Wirkte in Alexandria und schrieb die „Elemente“, das erfolgreichste Mathematikbuch aller Zeiten. Über sein Leben weiss man fast nichts, alle Bilder von ihm sind Fantasie."),
    ("Archimedes", "Archimedes (um 287–212 v. Chr.)", "Aus Syrakus auf Sizilien. Er soll in der Badewanne „Heureka!“ gerufen haben. Als die Römer die Stadt eroberten, tötete ihn ein Soldat, angeblich während er Figuren in den Sand zeichnete."),
    ("Muhammad ibn Musa al-Khwarizmi", "Al-Chwarizmi (um 780 bis um 850)", "Persischer Gelehrter am „Haus der Weisheit“ in Bagdad. Sein Buch über indische Ziffern brachte das Rechnen mit der Null in die islamische Welt und später nach Europa. Das Bild zeigt eine moderne Statue, wie er wirklich aussah, weiss niemand."),
    ("Fibonacci", "Leonardo von Pisa, genannt Fibonacci (um 1170 bis nach 1240)", "Kaufmannssohn aus Pisa, der in Nordafrika rechnen lernte. Die Statue auf dem Bild entstand erst im 19. Jahrhundert, ein echtes Porträt gibt es nicht."),
    ("Gerolamo Cardano", "Gerolamo Cardano (1501–1576)", "Arzt, Astrologe und leidenschaftlicher Spieler aus Pavia. Er schrieb das erste Buch über Wahrscheinlichkeiten beim Würfeln. Die kardanische Aufhängung heisst nach ihm, obwohl er sie nur beschrieben hat."),
    ("John Napier", "John Napier (1550–1617)", "Schottischer Gutsherr. Er erfand Rechenstäbchen, die „Napierschen Knochen“, und tüftelte nebenbei an Kriegsmaschinen. Viele Nachbarn hielten ihn für einen Zauberer."),
    ("René Descartes", "René Descartes (1596–1650)", "„Ich denke, also bin ich.“ Er lag am liebsten bis mittags im Bett. In Stockholm musste er Königin Christina um fünf Uhr früh unterrichten und starb dort im ersten Winter."),
    ("Pierre de Fermat", "Pierre de Fermat (1601–1665)", "Jurist in Toulouse, Mathematik war sein Hobby. Seine Ergebnisse schickte er meist ohne Beweis in Briefen. Einer seiner Randnotizen liefen Mathematiker über 350 Jahre lang hinterher."),
    ("Blaise Pascal", "Blaise Pascal (1623–1662)", "Baute mit 19 eine Rechenmaschine, um seinem Vater, einem Steuerbeamten, zu helfen. Nach einem religiösen Erlebnis 1654 schrieb er vor allem über Glauben."),
    ("Isaac Newton", "Isaac Newton (1643–1727)", "Neben der Physik steckte er viel Zeit in Alchemie und Bibelauslegung. Als Leiter der königlichen Münze in London jagte er Falschmünzer und liess einige hinrichten."),
    ("Gottfried Wilhelm Leibniz", "Gottfried Wilhelm Leibniz (1646–1716)", "Universalgelehrter aus Leipzig. Er baute eine Rechenmaschine, die auch multiplizieren konnte, und träumte von einer Sprache, in der man Streit einfach ausrechnet."),
    ("Jacob Bernoulli", "Jacob Bernoulli (1655–1705)", "Basler aus der berühmten Mathematikerfamilie. Auf seinen Grabstein im Basler Münster wünschte er sich eine logarithmische Spirale. Der Steinmetz meisselte aus Versehen eine andere Spirale."),
    ("Johann Bernoulli", "Johann Bernoulli (1667–1748)", "Jacobs jüngerer Bruder und Lehrer von Leonhard Euler. Er erkannte dessen Talent und überredete den Vater, den Sohn Mathematik statt Theologie studieren zu lassen."),
    ("Leonhard Euler", "Leonhard Euler (1707–1783)", "Der Basler zierte die alte Zehnernote. Er wurde im Alter fast blind und blieb trotzdem enorm produktiv: 1775 schrieb er im Schnitt eine Arbeit pro Woche."),
    ("Joseph-Louis Lagrange", "Joseph-Louis Lagrange (1736–1813)", "Geboren in Turin, später in Berlin und Paris. Er half mit, das metrische System einzuführen, und liegt im Panthéon begraben."),
    ("Pierre-Simon Laplace", "Pierre-Simon Laplace (1749–1827)", "Berechnete die Bewegungen des Sonnensystems. Als Napoleon fragte, wo in seinem Werk Gott vorkomme, soll er geantwortet haben: „Diese Hypothese brauchte ich nicht.“"),
    ("Joseph Fourier", "Joseph Fourier (1768–1830)", "Begleitete Napoleon nach Ägypten. Er erkannte als einer der Ersten, dass die Atmosphäre die Erde wärmt, und gilt deshalb als Entdecker des Treibhauseffekts."),
    ("Carl Friedrich Gauss", "Carl Friedrich Gauss (1777–1855)", "Der „Fürst der Mathematik“ war auf der alten 10-Mark-Note. Mit 24 fand er den verschollenen Zwergplaneten Ceres wieder, indem er die Bahn aus wenigen Beobachtungen berechnete."),
    ("Sophie Germain", "Sophie Germain (1776–1831)", "Brachte sich Mathematik nachts bei Kerzenlicht selbst bei, weil ihre Eltern es ihr verboten. 1816 gewann sie den Preis der Pariser Akademie für eine Arbeit über schwingende Platten."),
    ("Augustin-Louis Cauchy", "Augustin-Louis Cauchy (1789–1857)", "Schrieb rund 800 Arbeiten. Weil er so viel einreichte, begrenzte die Pariser Akademie die Länge der Beiträge in ihrer Zeitschrift."),
    ("Niels Henrik Abel", "Niels Henrik Abel (1802–1829)", "Norweger, arm und mit 26 an Tuberkulose gestorben. Zwei Tage nach seinem Tod kam ein Brief mit einer Stelle in Berlin. Nach ihm heisst der Abelpreis, eine Art Nobelpreis der Mathematik."),
    ("Évariste Galois", "Évariste Galois (1811–1832)", "Überzeugter Republikaner, mehrmals verhaftet. Seine Theorie über Gleichungen verstand zu Lebzeiten kaum jemand, die Akademie verlor eines seiner Manuskripte sogar."),
    ("George Boole", "George Boole (1815–1864)", "Der Schuhmachersohn aus Lincoln studierte nie an einer Universität und wurde trotzdem Professor in Cork. Er brachte sich Latein, Griechisch und Mathematik selbst bei."),
    ("Bernhard Riemann", "Bernhard Riemann (1826–1866)", "Seine Geometrie gekrümmter Räume brauchte Albert Einstein ein halbes Jahrhundert später für die Allgemeine Relativitätstheorie."),
    ("Georg Cantor", "Georg Cantor (1845–1918)", "Geboren in Sankt Petersburg, Professor in Halle. Viele Kollegen lehnten seine Mengenlehre ab, Leopold Kronecker soll ihn einen „Verderber der Jugend“ genannt haben."),
    ("Felix Klein", "Felix Klein (1849–1925)", "Nach ihm heisst die Kleinsche Flasche, eine Fläche ohne Innen und Aussen. Er machte Göttingen zum Zentrum der Mathematik und setzte sich früh für Studentinnen ein."),
    ("Sofya Kovalevskaya", "Sofja Kowalewskaja (1850–1891)", "Ging eine Scheinehe ein, um zum Studium ins Ausland reisen zu dürfen. Als Kind war ein Zimmer ihres Elternhauses mit alten Vorlesungsnotizen über Analysis tapeziert."),
    ("Henri Poincaré", "Henri Poincaré (1854–1912)", "Gilt als letzter Mathematiker, der alle Gebiete überblickte. Er zeigte, dass schon drei Himmelskörper sich unvorhersehbar bewegen können, eine Wurzel der Chaostheorie."),
    ("David Hilbert", "David Hilbert (1862–1943)", "Prägte Göttingen über Jahrzehnte. Als Kollegen gegen eine Professorin waren, soll er gesagt haben, eine Fakultät sei doch keine Badeanstalt."),
    ("G. H. Hardy", "Godfrey Harold Hardy (1877–1947)", "Liebte Kricket und hasste Spiegel. Er war stolz darauf, dass seine Zahlentheorie keinen Nutzen habe. Heute steckt sie in jeder Verschlüsselung."),
    ("Srinivasa Ramanujan", "Srinivasa Ramanujan (1887–1920)", "Fast ohne Ausbildung fand er Tausende Formeln, viele ohne Beweis. Er sagte, eine Göttin zeige sie ihm im Traum. Manche seiner Notizen werden bis heute erforscht."),
    ("John von Neumann", "John von Neumann (1903–1957)", "Ungarisches Rechengenie, das angeblich ganze Seiten aus dem Telefonbuch auswendig konnte. Er prägte den Aufbau fast aller heutigen Computer und arbeitete an der Atombombe mit."),
    ("Kurt Gödel", "Kurt Gödel (1906–1978)", "Aus Brünn, später in Princeton eng befreundet mit Einstein. Aus Angst vor Vergiftung ass er nur, was seine Frau kochte, und verhungerte, als sie im Spital lag."),
    ("Paul Erdős", "Paul Erdős (1913–1996)", "Lebte aus dem Koffer und reiste von Kollege zu Kollege. Wer mit ihm einen Artikel geschrieben hat, hat die Erdős-Zahl 1, wer mit so jemandem, die Zahl 2."),
    ("Benoit Mandelbrot", "Benoît Mandelbrot (1924–2010)", "Arbeitete lange bei IBM. Er fragte, wie lang die Küste Grossbritanniens sei, und zeigte: Je feiner man misst, desto länger wird sie. Er prägte 1975 das Wort Fraktal."),
    ("John Forbes Nash Jr.", "John Nash (1928–2015)", "Erhielt 1994 den Wirtschaftsnobelpreis für seine Doktorarbeit über Spieltheorie, die nur 28 Seiten lang war. Sein Leben mit Schizophrenie zeigt der Film „A Beautiful Mind“."),
    ("Alexander Grothendieck", "Alexander Grothendieck (1928–2014)", "Baute die Geometrie völlig neu. 1991 zog er sich in ein Dorf in den Pyrenäen zurück und brach fast jeden Kontakt ab."),
    ("Terence Tao", "Terence Tao (geboren 1975)", "Mit 13 gewann er Gold an der Mathematik-Olympiade, so jung wie niemand vor ihm. Mit 31 bekam er die Fields-Medaille."),
]

WER = [
    ("Wer veröffentlichte 1614 die Logarithmen, mit denen Seefahrer und Astronomen plötzlich viel schneller rechneten?",
     "**John Napier**, ein schottischer Gutsherr. Fast gleichzeitig hatte der Toggenburger Uhrmacher Jost Bürgi ein ähnliches Verfahren gefunden, veröffentlichte es aber erst 1620. Laplace meinte später, die Logarithmen hätten das Leben der Astronomen verdoppelt."),
    ("Wer brachte mit seinem Rechenbuch „Liber Abaci“ 1202 die indisch-arabischen Ziffern nach Europa?",
     "**Leonardo von Pisa, genannt Fibonacci.** Im selben Buch steht die Aufgabe mit den Kaninchen, aus der die Folge 1, 1, 2, 3, 5, 8 … entsteht. Viele Kaufleute blieben trotzdem noch lange bei den römischen Zahlen."),
    ("Woher kommen die Wörter Algorithmus und Algebra?",
     "**Beide von einem Gelehrten in Bagdad um 820.** Aus seinem Namen al-Chwarizmi wurde in lateinischen Übersetzungen „Algorismus“. Und „al-dschabr“, das Ergänzen, stand im Titel seines Buches über Gleichungen."),
    ("Wer verband Algebra und Geometrie, indem er Punkte mit zwei Zahlen beschrieb, also mit Koordinaten?",
     "**René Descartes**, 1637 im Anhang seines „Discours de la méthode“. Darum heisst es kartesisches Koordinatensystem. Der Legende nach brachte ihn eine Fliege an der Zimmerdecke darauf. Pierre de Fermat fand unabhängig fast dasselbe."),
    ("Wer begründete 1654 in Briefen über ein abgebrochenes Glücksspiel die Wahrscheinlichkeitsrechnung?",
     "**Blaise Pascal und Pierre de Fermat.** Ein Spieler, der Chevalier de Méré, wollte wissen, wie man den Einsatz gerecht aufteilt, wenn ein Spiel vorzeitig endet."),
    ("Wer stritt mit Isaac Newton jahrelang darüber, wer die Differential- und Integralrechnung erfunden hatte?",
     "**Gottfried Wilhelm Leibniz.** Beide hatten sie unabhängig entwickelt, Newton früher, Leibniz veröffentlichte zuerst (1684). Die Royal Society gab Newton recht, ihr Präsident war allerdings Newton selbst. Unsere Schreibweise mit dx und ∫ stammt von Leibniz."),
    ("Wer stellte 1696 die Aufgabe, die Kurve des schnellsten Falls zu finden, und Newton löste sie angeblich in einer Nacht?",
     "**Johann Bernoulli.** Newton schickte die Lösung ohne Namen ein. Bernoulli soll gesagt haben, er erkenne den Löwen an seiner Klaue. Die gesuchte Kurve heisst Brachistochrone."),
    ("Wer stiess 1683 beim Zinseszins auf die Zahl 2,718…?",
     "**Jacob Bernoulli.** Er fragte, was passiert, wenn man die Zinsen immer öfter gutschreibt, jeden Monat, jeden Tag, jede Sekunde. Den Namen e gab der Zahl später Leonhard Euler."),
    ("Wessen Brief an Euler führte 1742 zur Vermutung, dass jede gerade Zahl grösser als 2 die Summe zweier Primzahlen ist?",
     "**Christian Goldbach.** Er schrieb eigentlich von drei Primzahlen, Euler brachte es in die heutige Form. Bewiesen ist die Goldbachsche Vermutung bis heute nicht, mit Computern geprüft aber bis 4 × 10¹⁸."),
    ("Wer rechnete als Schüler die Summe aller Zahlen von 1 bis 100 in wenigen Augenblicken aus?",
     "**Carl Friedrich Gauss**, so erzählt es eine Anekdote. Er bildete Paare: 1 + 100, 2 + 99 und so weiter, also 50 Paare zu je 101, macht 5050. Ob es genau so war, weiss man nicht."),
    ("Wer zeigte mit 18 Jahren, dass man ein regelmässiges 17-Eck nur mit Zirkel und Lineal konstruieren kann?",
     "**Carl Friedrich Gauss**, 1796. Seit der Antike hatte niemand eine neue solche Konstruktion gefunden. Danach entschied er sich für die Mathematik statt für alte Sprachen. Auf seinem Denkmal in Braunschweig ist ein 17-zackiger Stern."),
    ("Wer schrieb unter dem Männernamen „Monsieur LeBlanc“ Briefe an Gauss?",
     "**Sophie Germain.** Sie fürchtete, als Frau nicht ernst genommen zu werden. Als Napoleons Truppen 1806 Braunschweig besetzten, bat sie einen General, Gauss zu schützen. So flog ihr Geheimnis auf, und Gauss war begeistert."),
    ("Welcher 20-Jährige schrieb in der Nacht vor einem tödlichen Duell 1832 seine Ideen über Gleichungen auf?",
     "**Évariste Galois.** Veröffentlicht wurden seine Notizen erst 1846. Die Gruppentheorie, die darauf aufbaut, steckt heute in der Teilchenphysik ebenso wie in den Lösungswegen für den Zauberwürfel."),
    ("Wer bewies 1824, dass es für Gleichungen fünften Grades keine allgemeine Lösungsformel mit Wurzeln gibt?",
     "**Niels Henrik Abel.** Der Italiener Paolo Ruffini hatte es schon 1799 versucht, sein Beweis hatte aber eine Lücke. Abel liess seinen Beweis auf eigene Kosten drucken und quetschte ihn auf sechs Seiten, um Geld zu sparen."),
    ("Wer veröffentlichte 1545 die Lösungsformel für kubische Gleichungen, obwohl er versprochen hatte, sie geheim zu halten?",
     "**Gerolamo Cardano.** Niccolò Tartaglia hatte sie ihm verraten. Cardano berief sich darauf, dass Scipione del Ferro sie schon früher gefunden hatte. Es folgte ein erbitterter Streit."),
    ("Wer schuf 1854 eine Algebra der Logik, die nur zwei Werte kennt: wahr und falsch?",
     "**George Boole**, in „The Laws of Thought“. Er rechnete mit Aussagen wie mit Zahlen. Rund 80 Jahre später zeigte Claude Shannon, dass sich damit elektrische Schaltungen beschreiben lassen."),
    ("Welcher Cambridge-Professor erhielt 1913 einen Brief voller seltsamer Formeln aus Madras und holte den Absender nach England?",
     "**Godfrey Harold Hardy.** Der Absender war der Buchhalter Srinivasa Ramanujan. Hardy meinte, die Formeln müssten wahr sein, denn niemand hätte die Fantasie, sie zu erfinden."),
    ("Wer stellte im Jahr 1900 in Paris eine Liste von 23 ungelösten Problemen vor, die das ganze Jahrhundert prägten?",
     "**David Hilbert.** Am Kongress selbst trug er nur zehn davon vor. Einige, etwa die Riemannsche Vermutung, sind bis heute offen."),
    ("Welche Mathematikerin wurde 1889 in Stockholm ordentliche Professorin, als erste Frau in Europa seit Jahrhunderten?",
     "**Sofja Kowalewskaja.** In Deutschland durfte sie nicht einmal offiziell studieren, sie nahm Privatstunden bei Karl Weierstrass. Den Doktortitel verlieh ihr Göttingen 1874, sogar ohne mündliche Prüfung."),
    ("Welche Italienerin schrieb 1748 eines der ersten Lehrbücher der Analysis, in dem eine Kurve steht, die heute „Hexe“ heisst?",
     "**Maria Gaetana Agnesi.** Die Kurve hiess italienisch „versiera“. Ein Übersetzer verwechselte das mit „avversiera“, Hexe. Später widmete sich Agnesi ganz der Armenpflege."),
    ("Wer berechnete π in der Antike mit Vielecken mit 96 Ecken?",
     "**Archimedes.** Er fand heraus, dass π zwischen 3 10/71 und 3 1/7 liegen muss, also zwischen 3,1408 und 3,1429. Daher kommt die Schulnäherung 22/7."),
    ("Welcher chinesische Gelehrte kannte π schon im 5. Jahrhundert auf sieben Stellen genau?",
     "**Zu Chongzhi.** Er fand, dass π zwischen 3,1415926 und 3,1415927 liegt, und den Bruch 355/113. Fast 900 Jahre lang kam niemand genauer heraus."),
    ("Wer erfand 1883 das Spiel „Türme von Hanoi“ samt Legende von Mönchen, die 64 goldene Scheiben umschichten?",
     "**Édouard Lucas**, ein französischer Mathematiker. Für 64 Scheiben braucht man 2⁶⁴ − 1 Züge. Bei einem Zug pro Sekunde dauert das rund 585 Milliarden Jahre."),
    ("Wer erfand 1970 das „Spiel des Lebens“, in dem Zellen auf einem Gitter nach wenigen einfachen Regeln entstehen und sterben?",
     "**John Horton Conway**, britischer Mathematiker. Bekannt wurde es durch eine Kolumne von Martin Gardner. Conway selbst ärgerte sich später, vor allem dafür berühmt zu sein."),
    ("Wer bewies 1976 mithilfe eines Computers, dass vier Farben für jede Landkarte reichen?",
     "**Kenneth Appel und Wolfgang Haken** in Illinois. Der Rechner prüfte rund 1500 Sonderfälle und brauchte dafür über tausend Stunden. Viele Mathematiker mochten einen Beweis, den kein Mensch von Hand nachprüfen kann, lange nicht anerkennen."),
    ("Wer bewies 1998, dass die Pyramiden aus Orangen beim Gemüsehändler die dichteste Art sind, Kugeln zu stapeln?",
     "**Thomas Hales**, mit viel Computerhilfe. Johannes Kepler hatte das 1611 vermutet. Die Gutachter waren nach Jahren nur „zu 99 Prozent“ sicher, darum liess Hales den Beweis bis 2014 vollständig von Computern prüfen."),
    ("Welcher Physiker und spätere Nobelpreisträger fand in den 1970ern Kacheln, die eine Fläche lückenlos füllen, aber nie ein sich wiederholendes Muster bilden?",
     "**Roger Penrose.** Später entdeckte man solche Ordnungen auch in echten Kristallen, den Quasikristallen. Den Nobelpreis bekam Penrose 2020 allerdings für seine Arbeiten über Schwarze Löcher."),
    ("Wer fand 2023 die erste einzelne Kachelform, mit der man eine Fläche nur ohne Wiederholung füllen kann?",
     "**David Smith, ein pensionierter Drucktechniker aus England**, beim Basteln mit Papier. Mit drei Forschern bewies er es dann. Die Form heisst „Einstein“, nicht nach dem Physiker, sondern nach „ein Stein“."),
    ("Welcher Berner Bauernsohn lernte erst mit 14 schreiben und wurde einer der grössten Geometer des 19. Jahrhunderts?",
     "**Jakob Steiner** aus Utzenstorf. Er ging zu Pestalozzi nach Yverdon und wurde schliesslich Professor in Berlin. Rechnungen mochte er nicht, er wollte alles an Figuren sehen."),
    ("Welche Basler Familie brachte in drei Generationen acht bekannte Mathematiker hervor?",
     "**Die Bernoullis.** Die Brüder Jacob und Johann waren erbitterte Rivalen. Als Johann 1734 einen Preis der Pariser Akademie mit seinem Sohn Daniel teilen musste, warf er ihn aus dem Haus."),
    ("Wer begründete 1944 mit Oskar Morgenstern die Spieltheorie als eigenes Fach?",
     "**John von Neumann.** Ihr Buch „Theory of Games and Economic Behavior“ nahm Spiele wie Poker als Modell für die Wirtschaft. Heute nutzt man Spieltheorie für Auktionen, Verhandlungen und in der Biologie."),
    ("Wer bekam 2014 als erste Frau die Fields-Medaille, die höchste Auszeichnung der Mathematik?",
     "**Maryam Mirzakhani** aus Iran, Professorin in Stanford. Sie erforschte gekrümmte Flächen und die Bahnen von Billardkugeln darauf. Ihre Ideen zeichnete sie auf riesige Papierbögen am Boden, ihre kleine Tochter hielt das für Malerei. Sie starb 2017 mit nur 40 Jahren an Krebs."),
    ("Welcher amerikanische Mathematiker liess seinen neunjährigen Neffen einen Namen für die Zahl 10¹⁰⁰ erfinden?",
     "**Edward Kasner.** Der Neffe Milton Sirotta schlug „Googol“ vor. Die Suchmaschine Google ist nach dieser Zahl benannt, nur anders geschrieben."),
]

ZEICHEN = [
    ("Wer führte 1557 das Gleichheitszeichen ein, und warum zwei Striche?",
     "**Robert Recorde**, ein walisischer Arzt und Mathematiker. Nichts sei gleicher als zwei parallele Linien, schrieb er. Seine Striche waren noch viel länger als unsere."),
    ("In welchem Buch tauchten 1489 die Zeichen + und − erstmals gedruckt auf?",
     "**Im Rechenbuch von Johannes Widmann, gedruckt in Leipzig.** Dort standen sie aber für Überschuss und Fehlmenge bei Waren, noch nicht für Rechenarten."),
    ("Wer führte 1655 das Zeichen ∞ für unendlich ein?",
     "**John Wallis**, ein englischer Mathematiker. Warum genau diese Form, erklärte er nicht. Vielleicht kommt sie von einer alten Schreibweise der römischen Zahl 1000."),
    ("Wer benutzte 1706 als Erster den griechischen Buchstaben π für die Kreiszahl?",
     "**William Jones**, ein walisischer Mathematiker. Durchgesetzt hat sich das Zeichen erst, als Leonhard Euler es in den 1730er-Jahren übernahm. π ist der Anfangsbuchstabe des griechischen Worts für Umfang."),
    ("Wer führte die Schreibweisen f(x) für Funktionen, Σ für Summen und i für die Wurzel aus −1 ein?",
     "**Leonhard Euler.** Kaum jemand hat unsere mathematische Schrift so stark geprägt. Auch e für die Zahl 2,718… geht auf ihn zurück."),
    ("Wer führte 1631 das Malzeichen × ein und erfand den Rechenschieber?",
     "**William Oughtred**, ein englischer Pfarrer. Der Rechenschieber blieb über 300 Jahre das wichtigste Rechengerät der Ingenieure, bis zum Taschenrechner. Auch die Apollo-Astronauten hatten einen dabei."),
    ("Wer verwendete 1525 als Erster das Wurzelzeichen √?",
     "**Christoff Rudolff**, ein Rechenmeister aus Schlesien, in seinem Buch „Coss“. Das Zeichen ist vermutlich ein verzogenes kleines r für „radix“, lateinisch Wurzel."),
    ("Wer warb 1585 in einem schmalen Büchlein dafür, mit Dezimalzahlen statt mit Brüchen zu rechnen?",
     "**Simon Stevin**, ein flämischer Ingenieur. Er schlug auch schon vor, Münzen, Masse und Gewichte dezimal zu teilen. Umgesetzt wurde das erst gut 200 Jahre später mit dem metrischen System."),
    ("Wer schrieb um 628 in Indien als Erster Rechenregeln für die Null auf?",
     "**Brahmagupta.** Er wusste zum Beispiel, dass eine Zahl minus sich selbst null ergibt. Nur beim Teilen durch null lag er daneben: 0 geteilt durch 0 war für ihn 0."),
]


def illustrate(categories, pictures):
    entries = [dict(title=t, slug=t.lower().replace(" ", "-"), name=n, key=f"**{n}.** {text}") for t, n, text in PORTRAITS]
    for e in entries:
        e["slug"] = "".join(c if c.isalnum() and c.isascii() else "-" for c in e["title"].lower()).strip("-")
    kept, skipped = fetch_photos(entries, pictures, "mathe", max_side=640, log=lambda *_: None)
    for s in skipped:
        print("  übersprungen", s)
    with open(os.path.join(pictures, "..", "Bildnachweise.md"), "w", encoding="utf-8") as f:
        f.write("Bilder von Wikimedia Commons (gemeinfrei oder Creative Commons), verkleinert:\n\n")
        f.writelines(f"- {e['name']}: {e['source']} ({e['lic']}{', ' + e['artist'] if e['artist'] else ''})\n" for e in kept)
    result = {"Wer ist das?": [("Wer ist das?", f"{e['key']}\n\n_{e['credit']}_", e["photo"]) for e in kept]}
    result.update({k: v for k, v in categories.items() if k != "Wer ist das?"})
    return result


CATEGORIES = {
    "Wer ist das?": [("Wer ist das?", f"**{n}.** {text}") for _, n, text in PORTRAITS],
    "Wer war's?": WER,
    "Zeichen und Zahlen": ZEICHEN,
}
