# M-Lens Studio — Leica M 6-Bit Coding & `MLENS.TXT` Builder

A self-contained, offline-capable browser app for mapping third-party Leica M-mount lenses to Leica 6-bit codes, generating/editing `MLENS.TXT` override files (for SIGMA fp + Leica M-Adapter L workflows), and guiding you step-by-step through physically marking each lens flange.

**Live app (GitHub Pages):** https://wjhrdy.github.io/sigma-fp-mlens-studio/

## Features

- **173-lens M-mount database**: Voigtlander (VM/LTM), Carl Zeiss ZM, Thypoch, Light Lens Lab, 7Artisans, TTArtisan, Konica M-Hexanon, Minolta M-Rokkor, Laowa, Mandler, MS-Optical, Mr. Ding, Brightin Star, Canon/Nikon LTM, and Leica M reference lenses — plus a custom lens form.
- **Conflict-free 6-bit code assignment**: picks the closest unused Leica 6-bit code (preferring the 36 proven M-Adapter L Leica T codes first) and highlights any duplicate codes.
- **Full `MLENS.TXT` round-trip**: import an existing `MLENS.TXT` via file picker, drag-and-drop, or paste; add/edit/remove entries; export sanitized 7-bit ASCII `MLENS.TXT` (`LensMake` ≤20 chars, `LensModel` ≤60 chars, 8,188-byte guard).
- **Accurate rear M-mount stamping guide**: CAD-accurate SVG diagram calibrated to `Leica_6bit_V5C4.stl` (6-bit pits at 12 o'clock clockwise, lock notch at ~7:45, red mounting dot at ~6:45), with Top/Bottom orientation toggle, Silver/Black mount finish toggle, V5C4 guide overlay, and persistent stamping checkboxes.
- **Built-in 3D-printable guide download**: one-click download of `Leica_6bit_V5C4.stl` directly from the page.

## `MLENS.TXT` Format

```text
# code, make, model, focal_mm, max_fnum
26, Voigtlander, Voigtlander APO-Lanthar 28mm F2, 28.0, 2.0
6, Mandler, Mandler 35mm F2 7-Element, 35.0, 2.0
```

## Building Locally

Zero dependencies beyond Python 3:

```bash
python3 -B build_studio.py
python3 -B -m unittest test_studio.py -v
```

Open `index.html` directly in any browser.

## Attribution & License

- The included 3D-printable coding template (`assets/Leica_6bit_V5C4.stl`, also embedded inside `index.html`) is **Leica M lens 6bit coding M mount frame template with lock (V5C4)** by **yukosteel**:
  https://www.printables.com/model/911935-leica-m-lens-6bit-coding-m-mount-frame-template-wi
- Licensed under **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)** — see `LICENSE`.
