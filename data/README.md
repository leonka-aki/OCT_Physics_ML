# Daten

`spectrum.csv` enthält das typische Herstellerspektrum der M565F3 von Thorlabs.
Quelle ist die bereitgestellte Herstellerdatei `M565F3_data.xlsx`, Blatt
`Spectrum`, Spalten `Wavelength (nm)` und `Normalized Intensity`.
Alle 3648 Wellenlängenpunkte wurden übernommen. Für die Verwendung als relative
Leistungsdichte wurden 17 negative Intensitätswerte auf null gesetzt.

```sh
python experiments/validate_spectrum.py --spectrum-csv data/spectrum.csv
```

Weitere lokale Messdaten und generierte Simulationsdaten werden in diesem
Verzeichnis von Git ignoriert.
