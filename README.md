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
python experiments/validate_spectrum.py --spectrum-csv data/spectrum.csv --index 1.0
```

Änderungen laufen über Feature-Branches und Pull Requests. Experimentparameter werden
mit dem Code versioniert. Messdaten und generierte Volumina bleiben lokal unter `data/`.
