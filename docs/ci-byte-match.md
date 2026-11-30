# Byte-match CI

`.github/workflows/byte-match.yml` builds the repository with the real compiler and a retail
executable on a GitHub-hosted runner and checks that the numbers published in `progress/`,
`README.md` and `docs/progress.md` are what that build measures. It is a **draft and ships
disabled**: nothing runs until you do the setup below, because the retail executable cannot be in
this repository.

The ordinary CI (`ci.yml`) has neither the compiler nor the retail image, so it can only check
that the committed snapshots are consistent with each other (`tools/progress.py --validate-dir`).
This workflow closes the gap: it can fail when the snapshots, and so the progress site and the
README badges, say something a build does not reproduce.

## What the job does

| Step | Fails when |
|---|---|
| Fetch the retail executable (private repository, read-only deploy key) | the key, the repository variable or the file is missing; the file's SHA-1 is not `3929cd7c02be944f25ec6b924e5f1eab9bc5e9cb` |
| Fetch the toolchain | a download's SHA-256 differs from the pin in the workflow, or the two Metrowerks executables' SHA-1 differ |
| `python configure.py && ninja` | the loadable image or the ELF does not equal retail's SHA-1 (the last edge of `ninja`) |
| `python tools/verify.py --json build/verify.json` | the report is not written (its exit status is not the gate: it is 1 while any row is `SIZE_MISMATCH` or worse) |
| `ninja reloc literals data defuse` | a gate that needs the compiler or the retail image fails |
| `python tools/link_report.py` | never; its summary goes to the run's step summary |
| `python tools/progress.py --report build/verify.json --linked-report build/linked_report.json --check-dir progress --readme README.md` | the committed snapshot differs from the measurement |

`--check-dir` measures the same way `--write-dir` does, from the verifier report and the linked
report of the build, and compares every file of the snapshot: `metrics.json` (the matched set and
the linked-from-C set as address lists, the byte totals for game code, vendor code and the whole
executable, the status counts and both image hashes) and the four badge files. The two report
paths `metrics.json` records are the only fields it ignores, because a CI checkout and a
development worktree name them differently. With `--readme` it also checks the figures that
`README.md` and `docs/progress.md` quote. A difference is printed by name:

```text
progress: error: the committed snapshot in progress is not what this build measures:
  metrics.json: matching.addresses: 1 only in the committed snapshot (00123456)
  metrics.json: matching.count: committed 8184, this build measured 8183
  game_code.json: message: committed "99.00% (3,400/3,450 KiB)", this build measured "98.07% (3,384/3,450 KiB)"
```

so a function the snapshot claims and the build does not reproduce is in the output, not only a
count. On failure the job also uploads the snapshot the build measured (artifact
`measured-progress`: addresses and counts, nothing retail), which is what a refresh would commit.
The snapshot is refreshed from a green gate as before (`Regenerating the snapshots` in
[progress.md](progress.md)); this job only checks it.

The job runs on pushes to `main` and by hand, never on pull requests. It holds the deploy key and
runs repository scripts, so it must not run a pull request's code; fork pull requests would get no
secrets in any case.

## The toolchain

Everything the build needs besides the retail executable is a public download, pinned in the
workflow's `env:` block by SHA-256.

| Tool | Source | Pin |
|---|---|---|
| Metrowerks `mwccps2.exe` and `mwldps2.exe`, CodeWarrior PS2 3.0.1 build 210 (060308) | the `mwcps2-3.0.1b210-060308.tar.gz` asset of the `compilers` release of [decompme/compilers](https://github.com/decompme/compilers/releases/tag/compilers), the package decomp.me ships | archive SHA-256 `456746b7...85502c5`, 2,542,538 bytes. Inside: `mwccps2.exe` (2,180,096 bytes, SHA-1 `f97b1b21...fd1`), `mwldps2.exe` (632,832 bytes, SHA-1 `8baea50e...e18`), `LMGR326B.DLL`, `LMGR8C.DLL`, `asm_r5900_elf.exe`, `eefixup.exe`, `eelibgen.exe`, `eelibld.exe` |
| [wibo](https://github.com/decompals/wibo) 1.2.0, `wibo-x86_64` | its release | SHA-256 `13f86a2d...f85af` |
| ee-gcc 2.96-ee-001003-1, for the CRI units | the `ee-gcc2.96.tar.xz` asset of the same release | archive SHA-256 `0590d2ca...1fd0a` |
| GNU assembler and `objcopy`, R5900 target | apt `binutils-mipsel-linux-gnu` | whatever the runner image serves (2.42 on `ubuntu-24.04`); see below |
| `ninja`, Python 3.12 and `requirements.txt` | apt, `actions/setup-python`, pip | none |

The two Metrowerks executables in decomp.me's package are byte-identical (SHA-1) to the
`mwcps2-3.0.1b210-060308` install this repository was developed against, and no unit is built with
another Metrowerks build (`config/compilers.txt` names no b119 unit), so nothing else is fetched. The
`compilers` release tag is not immutable, which is why the archive hash is pinned: a changed asset
fails the step instead of changing the build. If the asset ever disappears, put the same archive in
the private repository beside the retail executable and fetch it from there with the same hash.

wibo runs the two `.exe` files; the build wants them directly executable, so the workflow writes the
one-line wrappers [building.md](building.md) describes (`exec wibo .../real/mwccps2.exe "$@"`), and
`mwldps2.exe` is looked up beside `mwccps2.exe` as the build expects.

### Measured

The steps of the workflow were run, in order, in bash on Debian 13 (WSL2, x86-64, 24 cores) from
a clean export of the tree, with the pinned downloads and a local copy of the retail executable
(`apt` steps were no-ops there: the packages were installed):

| | |
|---|---|
| `python configure.py` (extract `image.bin`, split with splat, write `build.ninja`) | 27 s |
| `ninja`, from scratch (`-j8`) | 51 s; 251 C objects linked, 9,337 functions from C, 3,854 from retail's bytes (4 of them matched functions demoted by the link checks); loadable image `9203646d...` and ELF `3929cd7c...` both OK |
| `tools/verify.py --json` | 58 s; 8,181 of 8,245 first-party functions `MATCH` |
| `ninja reloc literals data defuse` | 4 s, 33 s, 6 s, 5 s; all green |
| `progress.py --check-dir progress --readme README.md` | passes: game code 98.07% (8,181 of 8,245 functions, 3,465,108 of 3,533,252 bytes), whole executable 73.55%, 8,182 essential functions linked from C |

A GitHub-hosted runner has 4 vCPUs, so expect several times these wall times: roughly 15 to 25
minutes in all (an estimate, not a measurement); `timeout-minutes` is 60.

Two variations were measured against the same tree, to see how much the choice of host matters:

- **Assembler.** The same build with the Ubuntu 24.04 `binutils-mipsel-linux-gnu` package
  (2.42-2ubuntu1cross5, unpacked and run on the Debian host) produces a byte-identical
  image, the same verifier report and the same `--check-dir` result as Debian's 2.44. The 455
  assembled chunk objects that differ do so only in the ELF container's layout (the file offsets of
  their sections; each is identical to its twin once both are rewritten by `objcopy`), never in
  the image they link into. The job therefore uses the runner's own package and no container.
- **ee-gcc.** The decomp.me package and the copy this repository's developers use differ in 73
  bytes of `cc1`'s program-header table (the segments are listed in another order) and nowhere else.
  The verifier report and the snapshot check are identical with either.

### The native Linux compiler

A native Linux build of the compiler exists: `mwccps2-native64-linux-amd64` from
[sozud/mweppc](https://github.com/sozud/mweppc/releases) (releases `mwccps2-v1.0.0` and
`mwccps2-v1.0.1`; its `PS2_3_0_1` configuration is "PS2 3.0.1 b210"). Measured against wibo plus
the original `mwccps2.exe` on the b210 units' own command lines (v1.0.0, 237 units tried): every one of
the 214 units both compilers built produced a byte-identical object; 34 s against 48 s serial,
8.9 s against 9.5 s at `-j8`. It is **not used** because:

- it aborts (`not implemented: COS_FileMakeSpec`) on any `#line N "file"` directive, which
  `src/Main/g_data.c` uses so that `__FILE__` in its asserts matches retail's string; the
  original compiler under wibo compiles that file. Re-measured against v1.0.1: still aborts;
- it is a compiler only: `mwldps2.exe` still needs wibo and the original linker;
- at `-j8` the gain is under 10%, and a hosted runner is the case where it would matter least.

Revisit it if the `#line` case is fixed upstream; the switch would be one wrapper line.

## What you need to set up

Nothing below exists yet and nothing in this repository creates it.

1. **A private repository** for the retail executable, for example `<you>/p3fes-orig`, containing
   `SLUS_216.21` (9,096,860 bytes, SHA-1 `3929cd7c02be944f25ec6b924e5f1eab9bc5e9cb`) at its root.
   (Any path works; set `P3_ORIG_PATH` below.) It holds copyrighted data: keep it private.
2. **A deploy key.** `ssh-keygen -t ed25519 -N "" -C p3fes-ci -f p3fes-ci`. Add `p3fes-ci.pub` to
   the private repository (Settings, Deploy keys), **without** write access.
3. **A secret in the public repository** (Settings, Secrets and variables, Actions, Secrets):
   `ORIG_DEPLOY_KEY`, the contents of the private key file `p3fes-ci`. Delete the local copy of the
   key afterwards if you do not need it.
4. **Variables in the public repository** (same page, Variables):
   - `P3_ORIG_REPO` = `<you>/p3fes-orig`;
   - `P3_ORIG_PATH` = the file's path in that repository, only if it is not `SLUS_216.21`;
   - `P3_BYTE_MATCH` = `true`. This is the switch: the job is skipped while it is unset.
5. Optional hardening: attach the job to a GitHub *environment* with required reviewers and move the
   secret there, so that a run waits for approval (`environment: retail-build` under the job).
6. Push to `main`, or run the workflow by hand (Actions, Byte-match build, Run workflow).

The checkout of the private repository uses `actions/checkout` with `ssh-key`, which needs `git`
and `ssh` on the runner (the hosted images have both).

### Not exercised

These parts could only be checked statically (`actionlint` is clean on all three workflows) and
will be exercised for the first time by the first run:

- the checkout of the private repository by deploy key and the secret/variable plumbing;
- `sudo dpkg --add-architecture i386` and `apt-get install libc6:i386` on the hosted image (ee-gcc is
  a 32-bit program). If apt cannot serve `libc6:i386` there, fetch the `libc6_*_i386.deb` of the
  image's release, `dpkg -x` it, and run ee-gcc through the extracted loader;
- `actions/setup-python` with `cache: pip`, and `actions/upload-artifact`;
- wibo on the hosted kernel. It ran here on a WSL2 kernel; hosted runners are what decomp projects
  normally run wibo on.

## Keeping it current

- Refresh `progress/` from a green gate as before; the job passes when the committed snapshot is the
  measurement of the commit it runs on. A commit that changes the matched or linked set without
  refreshing the snapshot fails it, naming the functions.
- A pinned download that changes upstream fails its own step with the expected and the actual
  SHA-256. Update the pin only after checking that the new bytes are the compiler you mean (the
  two executables' SHA-1 are checked separately).
- If `ubuntu-24.04` is retired, move `runs-on` and re-measure: the assembler and `python` versions are the
  parts of the host that reach the build.
