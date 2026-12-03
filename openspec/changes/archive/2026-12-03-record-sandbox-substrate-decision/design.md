# record-sandbox-substrate-decision — design

## The question

`--sandbox` runs every proof command inside `bwrap`. Should that boundary be a virtual
machine instead — a `microvm.nix` guest, which is a NixOS system declared as a flake output
and booted on cloud-hypervisor or qemu?

## Measurements

Taken on the workstation, `x86_64-linux`, WSL2, `/dev/kvm` present.

| Boundary | Cost per unit | Method |
| --- | --- | --- |
| `bwrap`, as this repository builds it | **5.82 ms median**, p90 6.36, 40 spawns | `council.domain.sandbox.command()` with `/home` and `/root` masked |
| `microvm.nix`, cloud-hypervisor | **6.70 s** to a service (guest uptime 6.59 s) | boot to `multi-user.target`, unprivileged |
| `microvm.nix`, qemu, prepopulated store | **8.2 s** | same, `storeOnDisk = true` |
| `microvm.nix`, qemu, host `/nix/store` over 9p | **29.1 s** | same, store shared |

<!-- shortcut: the guest figures are quoted from the phoenix measurement of
     2026-12-02, not re-run here (this repo has no microvm input) -- re-measure
     them the day one is added -->

Every review runs `provenance`, `repro` and `command` proofs — tens of spawns per review.
At 5.82 ms the whole set costs what one guest boot costs hundreds of times over.

## Decisions

| # | Decision | Options rejected | What would reopen it |
| --- | --- | --- | --- |
| D1 | The sandbox stays `bwrap`. | (a) `microvm.nix` guest per review; (b) one long-lived guest with commands shipped in; (c) no boundary, trust the caller. | A proof that needs a kernel of its own — a service, a daemon, a distribution the host cannot provide. None is in the pipeline. |
| D2 | A guest **per review** is not viable even as an option. | Boot cost amortised over a review: 6.7–8.2 s against a 5.82 ms spawn, and the store share that would make it cheaper needs root (`virtiofsd`: `Can't drop privilege as nonroot user`), which a review process must not have. | A reviewer that runs the reviewed code as a *service* rather than as a command, where the boot is paid once. |
| D3 | `microvm.nix` is not adopted here as a **test harness** either. | Using its runner to boot the test guests. | It is a runner, not a harness: its own checks are `make-test-python.nix` with `wait_for_unit`, the layer `runNixOSTest` already wraps. Adopting it would add a second test dialect, not remove one. |
| D4 | `nix-vm-test` is not adopted for the same purpose. | Its multi-distribution images. | It targets `archlinux`, `debian`, `fedora`, `rocky`, `ubuntu`. Every guest here is NixOS, so it has no target in this repository. |

## What this does not claim

The sandbox is **not** a containment boundary. `docs/COMPARISON.md` lists "a sandbox is a
complete security boundary" among the non-claims, and `FOUNDATIONS.md` §6 makes an
unavailable sandbox a start failure rather than a degraded run. The boundary's job is
provenance: the repository readable, the user's home not, the same command the same way
every time. That job does not need a kernel.

## Where

`docs/FOUNDATIONS.md` §6 gains the **Substrate** paragraph. `domain/sandbox.py` is untouched.
