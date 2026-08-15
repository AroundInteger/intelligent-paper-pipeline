# Perfect P-adic Sports Framework

MATLAB implementation of a hierarchical sports analytics framework using p-adic distance metrics and ultrametric clustering.

Build the perfect theoretical system first, validate clustering on ideal data, then progressively bridge toward real football/rugby datasets.

## Requirements

- **MATLAB** R2019b or later (R2020a+ recommended)
- **Statistics and Machine Learning Toolbox** (for `linkage`, `cluster`, `silhouette`, `discretize`)

Check toolboxes in MATLAB:

```matlab
>> ver
```

## Quick start (work computer)

### Option A — Clone from GitHub (recommended)

This project lives on branch `cursor/padic-sports-framework-1f1f` in the repository below. At your desk tomorrow:

```bash
git clone -b cursor/padic-sports-framework-1f1f \
  https://github.com/AroundInteger/intelligent-paper-pipeline.git padic-sports-work
cd padic-sports-work/padic-sports-framework
```

Then in MATLAB:

```matlab
cd('/path/to/padic-sports-work/padic-sports-framework')
run_framework
```

### Option B — Copy the folder only

If you prefer not to use Git, download the `padic-sports-framework/` folder from the GitHub branch (Code → Download ZIP), unzip, and open it in MATLAB.

### Option C — Dedicated repository (optional)

You do **not** need a separate GitHub repo to run this tomorrow. A dedicated repo is useful if you want long-term version control separate from other projects:

1. Create a new empty repo on GitHub (e.g. `padic-sports-framework`)
2. Copy this folder into it and push
3. Clone that repo on your work machine

## What runs

`run_framework.m` executes all seven steps:

1. Create the perfect hierarchical sport ("Hierarchical Dominion")
2. Generate perfect p-adic-aligned data (5 seasons)
3. Run p-adic clustering and verify silhouette > 0.9
4. Progressive degradation test (0–50% noise)
5. Build football bridge transformations
6. Synthetic Premier League clustering test
7. Validation framework and summary

Output:

- Console report with silhouette scores and tier recovery accuracy
- Plot saved to `figures/degradation_curve.png`

## Project structure

```
padic-sports-framework/
├── run_framework.m                  # Entry point — run this
├── perfect_padic_sports_framework.m # Main implementation
├── figures/                         # Created on first run
└── README.md
```

## Fixes applied from original draft

The source draft mixed Python string syntax with MATLAB. This version corrects:

- `'=' * 60` → `repmat('=', 1, 60)`
- Variable shadowing of built-in `perms`
- Pre-allocation of performance vectors in synthetic football generation
- Stub validation helpers (`check_hierarchical_preservation`, etc.) wired for future use

## Do you need GitHub?

| Approach | Good for |
|---|---|
| **No GitHub** | Copy folder to work machine via USB, email, or cloud drive |
| **GitHub branch (current setup)** | Pull on work machine in one command; keeps history |
| **New dedicated repo** | Long-term project; share with collaborators |

For tomorrow: **Option A above is the fastest path** if your work machine has Git and GitHub access.

## Troubleshooting

**"Undefined function 'linkage'"**  
Install Statistics and Machine Learning Toolbox.

**"Perfect system must achieve >0.9 silhouette score"**  
Re-run once — small random variation in degradation steps uses `rand()`. If it persists, check toolbox versions.

**Figures folder not created**  
Ensure MATLAB has write permission in the project directory.

## Next steps after baseline run

1. Add your rugby/football CSV data to a `data/` folder
2. Extend `build_football_bridge()` with real column mappings
3. Compare real-data silhouette scores against the validation thresholds (perfect > 0.9, synthetic > 0.6, real > 0.5)
