# Physikalisches Modell

## A-Scan mit Einzelreflektor

Der erste A-Scan modelliert die rekonstruierte OCT-Amplitude als Gauß-Hüllkurve
mit Einheitsamplitude. Für die geometrische Tiefe $z$, die Reflektortiefe $z_0$
und die Halbwertsbreite der Amplitude $w$ gilt

```math
A(z) = \exp\left[-4\ln(2)\left(\frac{z-z_0}{w}\right)^2\right].
```

Alle Tiefen und Breiten sind in Mikrometern angegeben. $z=0$ ist der Tiefenursprung
an der Probenoberfläche. Die Tiefenachse ist für diesen Test bereits geometrisch
definiert. Das Modell setzt die Breite direkt vor. Die Ableitung aus dem Spektrum
und die Umrechnung aus der optischen Weglänge sind spätere Schritte.

Das Validierungsskript verwendet einen Rasterabstand von 0,1 µm, einen Reflektor
bei 50,03 µm und eine Amplituden-FWHM von 4,0 µm. Es bestimmt die Peakposition
aus dem Rastermaximum und interpoliert die beiden Halbmaximum-Durchgänge linear.

## Spektral berechneter A-Scan

Das spektrale Modell verwendet die Leistungsdichte $S_\lambda$ pro Nanometer.
Es berechnet die normierte Amplituden-Hüllkurve direkt auf der Wellenlängenachse
mit der Trapezregel.

```math
A(z) = \frac{\left|\int S_\lambda(\lambda)
\exp\left[i\,\frac{2\pi}{\lambda}\,2n(z-z_0)\right]d\lambda\right|}
{\int S_\lambda(\lambda)d\lambda}.
```

Der Faktor $2$ beschreibt Hin- und Rückweg. In der Phase werden Wellenlänge und
Tiefe in derselben Längeneinheit verwendet. $n$ ist ein konstanter Brechungsindex.
Dispersion, Polarisation und wellenlängenabhängige Systemantwort können das
Messsignal zusätzlich beeinflussen. Eine bekannte spektrale Systemantwort kann
bereits in die übergebene Leistungsdichte einfließen.

In der Validierung entspricht die Leistungsdichte pro Nanometer einer Gauß-Kurve
in der Vakuum-Kreiswellenzahl $k=2\pi/\lambda$. Dazu wird bei der Erzeugung des
Referenzspektrums der Betrag des Jacobians $|dk/d\lambda|$ berücksichtigt.
Die analytische Amplituden-FWHM ist $\sqrt{2\ln 2}/(n\sigma_k)$.
Die numerische FWHM ergibt sich aus den beiden Halbmaximum-Durchgängen um den Peak.

Grundlage für Fourier-Zusammenhang und Gauß-Referenz ist Abschnitt 14.3.1 des
[TU-Delft-Skripts zu OCT](https://qiweb.tudelft.nl/aoi/opticalcoherencetomography/opticalcoherencetomography/).

## Polarisationsaufgelöster A-Scan

Das Modell beschreibt H-polarisierte Beleuchtung in einer homogenen
Saphirschicht bei Normalinzidenz und optischer Achse in der Probenebene
(a-Cut-Geometrie). Die außerordentliche Eigenachse bildet den Azimutwinkel
$\theta$ mit H. Der Reflektor ist skalar und für beide Eigenmoden identisch.
Beide Detektionskanäle haben gleiche Referenzverstärkung. Viertelwellenplatten,
spektrale Materialdispersion und Rauheit sind spätere Modellschritte.

Für jede Eigenmode $j$ wird vor der Projektion das Spektrum mit der Phase
$2k(\bar n z-n_j d)$ integriert. $d$ ist die Reflektortiefe, $z$ die auf den
mittleren Index $\bar n$ skalierte Scanposition und $k$ die Vakuum-Kreiswellenzahl.
Der Ausdruck enthält den Hin- und Rückweg. Nach Abzug desselben Scanträgers
für H und V lauten die projizierten komplexen Felder

```math
A_H = \cos^2\theta\,E_e + \sin^2\theta\,E_o,\qquad
A_V = \sin\theta\cos\theta\,(E_e-E_o).
```

Für die Karte wird der isolierte Reflektor bei $z=d$ ausgewertet.
Der V-Anteil ist $|A_V|^2/(|A_H|^2+|A_V|^2)$. In den Beispiel-A-Scans wird
ein H-Oberflächenecho an $d=0$ vor der Betragsbildung addiert.
Die Defektamplitude beträgt 20 % der Oberflächenamplitude.

Die konstanten Indizes $n_o=1{,}769488$ und $n_e=1{,}761386$ ergeben sich
bei 565 nm aus Malitson und Dodge (1972)
([ordentlich](https://refractiveindex.info/?book=Al2O3&page=Malitson-o&shelf=main),
[außerordentlich](https://refractiveindex.info/?book=Al2O3&page=Malitson-e&shelf=main)).
Zur Validierung prüft das Skript $A_V=0$ bei gleichen Indizes und bei
ausgerichteter Eigenachse. Im quasi-monochromatischen Grenzfall prüft es bei
45° zusätzlich den analytischen V-Anteil und die Leistungserhaltung.
