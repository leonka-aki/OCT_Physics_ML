# OCT_Physics_ML

Python-Projekt für die Simulation von OCT-Signalen und die Untersuchung physikalisch
informierter Eingangsmerkmale für die Erkennung von Subsurface Damage (SSD) in Saphir.

Die geplante Vergleichsstudie prüft, ob Merkmale aus dem OCT-Signal und dem Probenmodell
die Defekterkennung gegenüber einer Baseline mit OCT-Amplituden verbessern. Die
Oberflächenrauheit ist eine geplante Einflussgröße im Probenmodell.

## Installation

Python 3.11 oder neuer. Im Stammverzeichnis des geklonten Repos:

```sh
python -m venv .venv
```

Aktivierung unter Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Aktivierung unter Linux und macOS:

```sh
source .venv/bin/activate
```

```sh
python -m pip install -e .
python -c "from oct_physics_ml import physics, samples, simulation, reconstruction, features, learning"
```

## Aufbau

| Pfad | Inhalt |
| --- | --- |
| `src/oct_physics_ml/physics/` | Spektrum, Kohärenz, PSF, Rauschen, Streuung und Polarisation |
| `src/oct_physics_ml/samples/` | Oberflächen inklusive Rauheit, Risse und Phantome |
| `src/oct_physics_ml/simulation/` | Vorwärtsmodelle für A-Scans, B-Scans und Volumina |
| `src/oct_physics_ml/reconstruction/` | Rekonstruktion aus simulierten oder gemessenen Rohsignalen |
| `src/oct_physics_ml/features/` | Oberflächenabstand, lokales SNR und PSF-Korrelation |
| `src/oct_physics_ml/learning/` | Trainings- und Auswertungslogik |
| `experiments/` | Simulationsvalidierung und Merkmalsvergleich |
| `configs/` | Versionierte Parameter für reproduzierbare Experimente |
| `docs/physics/` und `docs/literature/` | Modellannahmen und Literatur |
| `notebooks/`, `tests/`, `data/` | Explorative Auswertung, automatisierte Prüfungen und lokale Daten |

## Erster Meilenstein

Das erste Experiment simuliert die rekonstruierte OCT-Amplitude eines
Einzelreflektors. Nach der Installation lässt sich der Test im Repo-Stammverzeichnis starten:

```sh
python experiments/validate_simulation.py
```

Der Lauf endet mit `PASS`, wenn die Peakposition höchstens um einen halben
Rasterschritt und die gemessene Amplituden-FWHM höchstens um 1 % abweicht.
Die [Modellannahmen](docs/physics/README.md) beschreiben Tiefenachse und Hüllkurve.
Raue Oberflächen, Risse und polarisationsaufgelöste Kanäle sind spätere Modellschritte.

Der spektrale Test prüft die Hüllkurve gegen eine analytische Referenz und gibt
die Amplituden-FWHM für ein synthetisches Spektrum mit 565 nm Zentrum und
105 nm spektraler FWHM aus.

```sh
python experiments/validate_spectrum.py
```

Für ein eigenes Spektrum erwartet das Skript eine CSV mit den Spalten
`wavelength_nm,power_density`, aufsteigenden Wellenlängen und Leistungsdichte
pro Nanometer in einer beliebigen linearen Einheit. Mit `--index` lässt sich
ein konstanter Brechungsindex setzen. `--half-span-um` vergrößert bei Bedarf
den simulierten Tiefenbereich um den Reflektor.

```sh
python experiments/validate_spectrum.py --spectrum-csv data/spectrum_565.csv --index 1.0
```

## Zwei Reflektoren vergleichen

Der Vergleich verwendet die drei Spektren `spectrum_445.csv`, `spectrum_565.csv`
und `spectrum_595.csv` aus `data/`.

```sh
python -m pip install -e ".[plots]"
python experiments/compare_reflector_peaks.py
```

Die Abbildung `data/ssd_peak_separation.png` zeigt Beispiel-A-Scans und den
Anteil der 16 getesteten Phasen mit getrenntem Defektpeak. Pro Spektrum wird
das komplexe Oberflächenecho mit einem verschobenen, skalierten und
phasengedrehten Defektecho addiert. Beide Peaks müssen nahe ihrer Sollposition
liegen. Das Minimum dazwischen muss mindestens 10 % unter dem kleineren Peak
liegen. Die halbe Suchfensterbreite beträgt höchstens die halbe Einzelpeak-FWHM
und höchstens 40 % des Reflektorabstands. Falls das Oberflächenecho allein
das Kriterium für zwei Peaks erfüllt, muss der kombinierte Defektpeak die
maximale Oberflächenamplitude in seinem Fenster um mehr als 20 % übersteigen.
Der Test verwendet die bekannten Reflektortiefen als Suchfenster. Er beschreibt Peaktrennung in der idealisierten Simulation.
Rauschen, Rauheit und Polarisation sind spätere Modellschritte.
Der Standardwert für den konstanten Index ist 1. Mit `--index` lässt er sich
für alle drei Spektren gemeinsam ändern.

## Kreuzsignal im Zwei-Kanal-A-Scan

```sh
python -m pip install -e ".[plots]"
python experiments/compare_polarization.py
```

Die Abbildung `data/polarization_reflector.png` zeigt den V-Anteil eines idealen
Reflektorechos über Tiefe und Azimut der Eigenachse sowie zwei H/V-A-Scans mit
Oberflächenecho. Der Standardlauf verwendet das M565F3-Spektrum und konstante,
für 565 nm ausgewertete Saphirindizes.
[Modellannahmen und Kontrollen](docs/physics/README.md#polarisationsaufgelöster-a-scan).

## Saphirschnitt und Dispersion

```sh
python experiments/compare_sapphire_cuts.py
```

Der Lauf erzeugt `data/sapphire_cut_dispersion.png`. Er vergleicht Richtungen
der c-Achse zur Strahlrichtung und stellt den numerischen Abstand der
Eigenmodenpeaks der Vorhersage aus den Gruppenindizes gegenüber.
Das Standard-Spektrum ist die M565F3. Weitere Spektren lassen sich mit
`--spectrum-csv` wählen. Der Ausgabeort ist über `--output` einstellbar.

Änderungen laufen über Feature-Branches und Pull Requests. Experimentparameter werden
mit dem Code versioniert. Messdaten und generierte Volumina bleiben lokal unter `data/`.
