# Beyond Conventional Roof Design: Reframing the Climate and Circularity Value of Biosolar Integration

Reproducibility package, version 1.0.0.

## Reproduce

Python 3.13.5; install pinned dependencies with `python -m pip install -r requirements.txt`. From the repository root run:

```sh
python scripts/model.py
python scripts/recovery.py
python scripts/validate.py
python scripts/plot.py
```

Numerical outputs are in `results/`. Generated analytical plots are in `generated_figures/`. The six approved manuscript PDFs in `figures/` are preserved unchanged; the plotting script reproduces numerical content, not the manually formatted publication artwork. Exact graphical layout regeneration from Python is not claimed. See PROVENANCE.md and DATA_LICENSE.md.

Data and calculations based on PVGIS – © European Union, Joint Research Centre.

Verify archived file integrity before running scripts using `sha256sum -c SHA256SUMS` (Linux/macOS with GNU coreutils).
