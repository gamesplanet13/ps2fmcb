# GP OPL Beta-2271 PS1 port (experimental)
Pinned upstream: ps2homebrew/Open-PS2-Loader b3a2199795fe89ba7e2dd7b843354472dff2c3eb.
The source overlay restores a dedicated PS1 Games menu with VCD enumeration and the legacy
POPStarter synthetic-ELF handoff, while preserving upstream PS2 functionality.
It also changes the cover-art default to on and migrates older cover-art settings once
(persist by saving changes). Existing ART images must use the correct game ID, e.g.
SLES_123.45_COV.png. No artwork or proprietary binaries are bundled.
PS1 scans USB/SMB POPS and POPS0–9 plus APA HDD __.POPS partitions; actual compatibility
requires a user-supplied POPSTARTER.ELF and the corresponding POPS environment.
Use FAT32 for initial USB testing. PS1 list is read-only. Build and actual hardware validation
are required; this is not a production release or FMCB installer.
The original artwork has not been committed to this public branch.
Legacy ELF handoff derived from Jay-Jay-OPL/OPL-Daily-Builds, AFL 3.0; loader startup/linker
files retain upstream notices. The upstream build carries LICENSE/CREDITS.
