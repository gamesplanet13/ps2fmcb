# Games Planet 2241 PS1 compatibility candidate
Base: upstream ps2homebrew/Open-PS2-Loader commit 39afed2bed96cfa2b90120f07fb32ffa5bf456c1.
PS1 is a separate VCD menu and uses the user's existing POPStarter setup (not included).
The overlay only touches frontend/menu/settings and the separate PS1 handoff; it does not change PS2 in-game core or IOP driver sources.
The CI builds unmodified upstream source and the PS1 overlay with the same toolchain for comparative testing.
Not hardware-tested. No claim of black-screen repair until both USB and MX4SIO PS2 launch and PS1 USB launch are tested on a real PS2.
