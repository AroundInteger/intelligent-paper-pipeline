# padic-sports-framework

Mathematical adventures in p-adic systems — a MATLAB framework for hierarchical sports analytics using p-adic distance metrics and ultrametric clustering.

Build the perfect theoretical system first, validate clustering on ideal data, then progressively bridge toward real football/rugby datasets.

## Requirements

- **MATLAB** R2019b or later (R2020a+ recommended)
- **Statistics and Machine Learning Toolbox** (for `linkage`, `cluster`, `silhouette`, `discretize`)

Check toolboxes in MATLAB:

```matlab
>> ver
```

## Quick start

```bash
git clone https://github.com/AroundInteger/padic-sports-framework.git
cd padic-sports-framework
```

In MATLAB:

```matlab
cd('/path/to/padic-sports-framework')
run_framework
```

No Git at work? Download ZIP from GitHub (**Code → Download ZIP**), unzip, and open the folder in MATLAB.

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
