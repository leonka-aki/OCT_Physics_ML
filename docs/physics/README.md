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
