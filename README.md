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

Das Repo enthält zunächst das installierbare Paketgerüst. Die Moduldateien beschreiben
ihre geplanten Aufgaben. Als erstes Experiment ist ein synthetischer A-Scan mit einem
Reflektor bekannter Tiefe geplant. `validate_simulation.py` soll anschließend die
Peakposition und die axiale Peakbreite gegen die Modellvorgaben prüfen. Darauf können
raue Oberflächen, Risse und polarisationsaufgelöste Kanäle aufgebaut werden.

Änderungen laufen über Feature-Branches und Pull Requests. Experimentparameter werden
mit dem Code versioniert. Messdaten und generierte Volumina bleiben lokal unter `data/`.
