# LsrR-PslrA MD data

This repository contains the reproducibility inputs and compact analysis
outputs for molecular dynamics simulations of the LsrR-DNA complex and three
LsrR point mutants. Raw trajectories are intentionally excluded.

## Systems

| System | Description | SOL | NA+ | Cl- |
|---|---|---:|---:|---:|
| `LsrR_PlsrA` | Reference LsrR-PslrA system | 176542 | 609 | 509 |
| `LsrR_P65A` | P65A mutant | 176551 | 611 | 509 |
| `LsrR_P95A` | P95A mutant | 176526 | 611 | 509 |
| `LsrR_P97A` | P97A mutant | 176571 | 611 | 509 |

Each system contains protein chains A-D, DNA chains E-F, TIP3P water, and
neutralizing Na+/Cl- ions.

## Simulation protocol

- GROMACS 2023.1
- CHARMM36 force field, July 2022 version
- TIP3P water
- 303.15 K and 1 bar
- 2 fs time step
- 100 ps NVT equilibration
- 100 ps NPT equilibration
- 100 ns production run (50,000,000 steps)
- Verlet neighbor searching
- Particle-mesh Ewald electrostatics with a 1.2 nm cutoff
- 1.2 nm van der Waals cutoff with a 1.0 nm switching distance
- Hydrogen-bond constraints enabled
- Nose-Hoover thermostat and Parrinello-Rahman barostat in NPT/production
- Production coordinate output every 10 ps (`.xtc`) and 20 ps (`.trr`)

The exact production input used for each replicated run is stored as
`md.tpr`. The corresponding expanded GROMACS parameters are available in
`mdout.mdp`.

## Repository contents

Each system directory contains:

- `*.mdp`: energy minimization, ion addition, NVT, NPT, and production
  parameters.
- `topol.top`, `topol_*.itp`, and `posre_*.itp`: system topology and position
  restraint files.
- `boxed.gro`, `processed.gro`, `solvated.gro`, and `solvated_ions.gro`: input
  structures at the main preparation stages.
- `complex_sorted_nonH_renamed.pdb`: prepared non-hydrogen complex used during
  system construction.
- `index_protein_dna.ndx`: index groups used by the simulation parameters.
- `md.tpr`: exact production-run input.
- `md.edr`: production energy time series.
- `*.log`: EM, NVT, NPT, production, and MMPBSA logs.
- `COM.prmtop`, `REC.prmtop`, `LIG.prmtop`, `mmpbsa_index.ndx`, and
  `gb_mmpbsa.in`: MMPBSA topology, indexing, and input files.
- `FINAL_RESULTS_MMPBSA.dat`: GB MMPBSA summary.
- `FINAL_RESULTS_MMPBSA.csv`: per-frame GB MMPBSA energies.
- `FINAL_DECOMP_MMPBSA.dat`: per-residue GB energy decomposition.
- `COMPACT_MMXSA_RESULTS.mmxsa` and `gmx_MMPBSA.log`: compact MMPBSA output and
  run log.
- `*.xvg`: selected time-series outputs where available.
- `rename_atoms.py`: atom renaming helper used for the reference system.

The shared CHARMM36 force field is stored as
`forcefield/charmm36-jul2022.ff.tgz`. It is identical to the force-field
directory used for all four systems.

## Data intentionally not included

Raw and derived trajectory files were excluded to keep the repository small
and suitable for GitHub. Excluded files include:

- `*.trr`
- `*.xtc`
- `md_results.pdb`
- `*.cpt`
- `_GMXMMPBSA_*.mdcrd.*`
- temporary GROMACS and gmx_MMPBSA work files

Consequently, the MD protocol and MMPBSA summaries can be inspected and the
simulation inputs can be recovered from this repository, but the original
trajectories must be obtained separately to rerun trajectory-dependent
analyses.

## Reproduction

Install GROMACS 2023.1 or a later version compatible with the supplied TPR
files. Extract the shared force field once:

```bash
tar -xzf forcefield/charmm36-jul2022.ff.tgz
```

Because each `topol.top` refers to `./charmm36-jul2022.ff`, make the extracted
force field available from every system directory:

```bash
for system in LsrR_*; do
    ln -sfn ../charmm36-jul2022.ff "$system/charmm36-jul2022.ff"
done
```

For each system, the main workflow is:

```bash
cd LsrR_PlsrA

gmx grompp -f em.mdp -c solvated_ions.gro -p topol.top -o em.tpr
gmx mdrun -deffnm em

gmx grompp -f nvt.mdp -c em.gro -r em.gro -p topol.top \
    -n index_protein_dna.ndx -o nvt.tpr
gmx mdrun -deffnm nvt

gmx grompp -f npt.mdp -c nvt.gro -r nvt.gro -t nvt.cpt -p topol.top \
    -n index_protein_dna.ndx -o npt.tpr
gmx mdrun -deffnm npt

gmx grompp -f md.mdp -c npt.gro -t npt.cpt -p topol.top \
    -n index_protein_dna.ndx -o md.tpr
gmx mdrun -deffnm md
```

Replace `LsrR_PlsrA` with `LsrR_P65A`, `LsrR_P95A`, or `LsrR_P97A` to repeat
the workflow. The NVT parameters generate initial velocities using
`gen_seed = -1`, so a new equilibration is not expected to reproduce the
original trajectory bit-for-bit. Use the included `md.tpr` when the exact
production input is required.

The recorded GB MMPBSA command for the reference system was:

```bash
mpirun -np 10 gmx_MMPBSA -O \
    -i gb_mmpbsa.in \
    -cs md.tpr \
    -ci mmpbsa_index.ndx \
    -cg 1 12 \
    -ct md_noPBC.xtc \
    -cp topol.top \
    -eo FINAL_RESULTS_MMPBSA.csv \
    -nogui
```

This command requires the excluded `md_noPBC.xtc` trajectory. The reference
system also includes `pb_mmpbsa.in` for its Poisson-Boltzmann calculation.

## File integrity

`MANIFEST.sha256` contains SHA256 checksums for every committed file except
the manifest itself. Verify the downloaded repository from its root with:

```bash
sha256sum -c MANIFEST.sha256
```

## Notes

- The repository records simulation inputs and compact outputs; it is not a
  substitute for archival storage of raw trajectories.
- MMPBSA values should be interpreted with the force field, sampling interval,
  and frame-selection settings recorded in the included input files.
