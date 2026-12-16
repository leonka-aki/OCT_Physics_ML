# Daten

`spectrum_565.csv` enthält das typische Herstellerspektrum der M565F3 von Thorlabs.
Quelle ist die bereitgestellte Herstellerdatei `M565F3_data.xlsx`, Blatt
`Spectrum`, Spalten `Wavelength (nm)` und `Normalized Intensity`.
Alle 3648 Wellenlängenpunkte wurden übernommen. Für die Verwendung als relative
Leistungsdichte wurden 17 negative Intensitätswerte auf null gesetzt.

`spectrum_595.csv` enthält das typische Herstellerspektrum der M595F2 von
Thorlabs aus `M595F2_data.xlsx`, Blatt `M595F2 Spectrum`. Alle 3648
Wellenlängenpunkte wurden übernommen. 297 negative Intensitätswerte wurden
auf null gesetzt.

`spectrum_445.csv` wurde aus der blauen Kurve im bereitgestellten Diagramm
„Avonec 3W Led 440nm-450nm“ digitalisiert. Die Achsenkalibrierung verwendet
die Gitternetzlinien. Die Kurve wurde auf einem 0,1-nm-Raster von 400,0 bis
493,9 nm abgetastet und auf ihr Maximum normiert. Die CSV deckt den
sichtbaren Ausschnitt ab. Die Zahlenauflösung der CSV entspricht keiner
Messgenauigkeitsangabe.

```sh
python experiments/validate_spectrum.py --spectrum-csv data/spectrum_565.csv
python experiments/validate_spectrum.py --spectrum-csv data/spectrum_595.csv
python experiments/validate_spectrum.py --spectrum-csv data/spectrum_445.csv
```

Weitere lokale Messdaten und generierte Simulationsdaten werden in diesem
Verzeichnis von Git ignoriert.
