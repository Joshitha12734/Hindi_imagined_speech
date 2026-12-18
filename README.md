# A Hindi Imagined-Speech Dataset for Thought-to-Text and Mental Health Applications

**Mahindra University · EEG / Brain–Computer Interface Research**

> **Research status:** Protocol and documentation development. This repository does **not** yet contain a released participant EEG dataset or validated thought-to-text or mental-health application.

This repository documents a proposed Hindi imagined-speech EEG research study, including the experimental protocol, draft participant materials, vocabulary specifications, metadata templates, preprocessing plan, and a PsychoPy task **prototype**.

## Quick navigation

| Area | Contents |
|---|---|
| [Research protocol](hindi-imagined-speech-eeg/docs/experimental_protocol.md) | Study design, current task specification, recording plan |
| [Project status](hindi-imagined-speech-eeg/docs/research_status.md) | Work items and pending approvals; may require updating |
| [Experiment prototype](hindi-imagined-speech-eeg/code/hindi_imagined_speech_application.py) | Local PsychoPy demonstration; *not* a hardware-connected acquisition script |
| [CAM-Net-inspired experiment](hindi-imagined-speech-eeg/code/experiments/camnet_inspired_hindi_psychopy.py) | Independent three-word PsychoPy adaptation with LSL markers and CSV event logs |
| [Event marker specification](hindi-imagined-speech-eeg/docs/event_marker_protocol.md) | Planned synchronization and event definitions |
| [Vocabulary](hindi-imagined-speech-eeg/vocabulary/) | Candidate/core/extended stimulus tables |
| [Participant materials](hindi-imagined-speech-eeg/participant_information_sheet.md) | Draft information, consent, recruitment, screening and instructions |
| [Metadata](hindi-imagined-speech-eeg/metadata/) | Example participant- and trial-level CSV schemas |
| [Preprocessing plan](hindi-imagined-speech-eeg/preprocessing/preprocessing_pipeline.md) | Proposed EEG preprocessing stages |
| [Ethical considerations](hindi-imagined-speech-eeg/docs/ethical_considerations.md) | Privacy, consent and data governance |
| [Complete technical README](hindi-imagined-speech-eeg/README.md) | Detailed study and repository information |

## Participant Forms & Research Materials

- [Participant form (Microsoft Forms)](https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=ZJH4ixGzykCilS4PXznRTkfNxxP-kLZMoHa9ZR33pdVUNzBDNU5RSFVTOVM1SkNXWkVWSVJUVE5FWi4u)
- [Participant information sheet](hindi-imagined-speech-eeg/participant_information_sheet.md)
- [Informed consent template](hindi-imagined-speech-eeg/informed_consent_form.md)

Use the form only in accordance with the approved study procedures. Do not publish participant responses in this repository.

## Research workflow

```mermaid
flowchart LR
 A[Protocol and ethics review] --> B[Screening and consent]
 B --> C[Pilot EEG acquisition]
 C --> D[Signal and marker QC]
 D --> E[Preprocessing and epoching]
 E --> F[Dataset construction]
 F --> G[Exploratory classification]
```

These steps show the **intended workflow**, not a claim that all stages are complete.

## Current protocol versus demonstration code

| Attribute | Current documented research protocol | Committed PsychoPy demo |
|---|---|---|
| Word classes | 6 | 3 (हाँ, नहीं, मदद) |
| Fixation | 0.5 s | 1.5 s |
| Word cue | 0.3 s | 2.0 s |
| Imagined speech | 3.0 s | 4.0 s |
| Rest | 1.0 s | 3.0 s |
| EEG synchronization | Requires device and validation | Marker printing only; no EEG hardware |

**Do not use the demo script as a research acquisition protocol without aligning its implementation with the approved design and validating synchronization.**

## Repository layout

```text
.
├── README.md                           # Project homepage and navigation
├── .gitignore                          # Local recordings and sensitive files excluded
└── hindi-imagined-speech-eeg/
    ├── README.md                       # Detailed technical overview
    ├── CHANGELOG.md
    ├── CITATION.cff
    ├── LICENSE
    ├── code/
    │   ├── hindi_imagined_speech_application.py
    │   ├── experiments/
    │   │   └── camnet_inspired_hindi_psychopy.py
    │   ├── analysis/
    │   ├── preprocessing/
    │   └── quality_control/
    ├── docs/
    │   ├── experimental_protocol.md
    │   ├── event_marker_protocol.md
    │   ├── ethical_considerations.md
    │   ├── participant_materials/
    │   └── ...
    ├── vocabulary/
    ├── metadata/
    ├── preprocessing/
    ├── data/
    │   ├── raw/
    │   └── processed/
    └── results/
```

The nested project directory is retained to avoid breaking existing links and relative paths. It can be flattened in a separate, tested change if desired.

## CAM-Net-inspired experiment (separate adaptation)

The [CAM-Net-inspired PsychoPy script](hindi-imagined-speech-eeg/code/experiments/camnet_inspired_hindi_psychopy.py) implements a visual-only Hindi adaptation of the CAM-Net paper's experimental paradigm; it is not the original authors' code or the current six-word protocol.

- Three words, four randomized blocks of 15 trials (60 trials total).
- Five preparation/imagery cycles per trial (300 imagery segments per completed session).
- Flip-aligned LSL marker emission, trial and event CSV logs.
- OpenBCI GUI must separately publish EEG via LSL; use LabRecorder to capture EEG and markers together.

```bash
cd hindi-imagined-speech-eeg
python -m pip install psychopy pylsl
python code/experiments/camnet_inspired_hindi_psychopy.py
```

Confirm protocol and hardware settings with the supervisor and validate timing and synchronization before participant recordings.

## Getting started with the prototype

The demonstration in [`code/hindi_imagined_speech_application.py`](hindi-imagined-speech-eeg/code/hindi_imagined_speech_application.py) requires Python and PsychoPy installed in a supported desktop environment.

```bash
cd hindi-imagined-speech-eeg
python -m pip install psychopy
python code/hindi_imagined_speech_application.py
```

This generates local trial/event CSV logs in `metadata/`. These are **not raw EEG signals**, and markers are currently simulated in the console. Follow local laboratory procedures and verify dependencies before experimental use.

## Ethics and responsible data handling

- Obtain applicable institutional approval and participant consent **before** research acquisition.
- Do not upload identifiable participant records, signed forms, raw EEG, or unapproved data releases.
- Keep coded datasets and directly identifying records separately, on approved storage.
- The stated mental-health application is a **long-term research motivation**, not a demonstrated diagnostic capability.

## Project documentation

For detailed timing, trial structure, data schemas, limitations and open decisions, see the [full research README](hindi-imagined-speech-eeg/README.md). Citation information is currently [provisional](hindi-imagined-speech-eeg/CITATION.cff) and must be updated before a formal release.

## Contributing

Changes to the protocol, recruitment wording or data release arrangements require supervisor/ethics review. Prefer pull requests that clearly describe what changed, why, and whether it affects existing scripts or metadata.
