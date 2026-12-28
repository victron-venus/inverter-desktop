# RustSec retirement notices and the zbus 6 migration

The Cargo Deny failure observed on 18 October 2026 is caused by three advisories
published on 16 October 2026. They are
**informational `unmaintained` advisories**, not by three newly disclosed
vulnerabilities:

- [RUSTSEC-2026-0370](https://rustsec.org/advisories/RUSTSEC-2026-0370.html): `zvariant`
- [RUSTSEC-2026-0371](https://rustsec.org/advisories/RUSTSEC-2026-0371.html): `zbus_names`
- [RUSTSEC-2026-0372](https://rustsec.org/advisories/RUSTSEC-2026-0372.html): `zvariant_derive`

These standalone crates were merged into zbus 6. Their retirement is described in
[the upstream release checklist](https://github.com/z-galaxy/zbus/issues/2043).
This does not imply that zbus 5 will receive future security updates: upstream's
[security policy](https://github.com/z-galaxy/zbus/blob/main/SECURITY.md) promises
updates for the latest release.

## Temporary decision

The original exception expired on **17 November 2026 at 00:00 UTC** and the guard
correctly rejected it. Following a new explicit user decision on 18 November
2026 (UTC), the same three retirement notices are deferred **until 1 December
2026 at 00:00 UTC**, when the guard fails closed again. The new review and its
limited beta-release authorization are recorded below.

The exception does not cover vulnerability advisories. No production dependency,
keyring backend, credential format, notification backend or Tauri version changes
as part of this decision.

At the initial review, stable versions of `notify-rust`, Tauri's opener plugin
and the Secret Service keyring stack still used zbus 5. The
[Tauri maintainer's recommendation](https://github.com/tauri-apps/plugins-workspace/issues/3716#issuecomment-6242183511)
is to coordinate the migration after initial zbus 6 patch releases.
[notify-rust's migration PR](https://github.com/hoodie/notify-rust/pull/294) was
not yet a released upgrade path; see the later dependency review below.

Locally forking the four dependency stacks would require a separate runtime
migration: zbus 6 removes its blocking API, changes runtimes and changes wire
types. Switching keyring implementations solely to remove a warning would also
need proof that existing encrypted configurations can still retrieve their key
from the same Secret Service item. The original decision kept the tested runtime
while tracking that upstream work; it did not qualify a runtime migration.

### Dependency review on 20 October 2026

The notification plugin is updated from 2.6.0 to 2.7.0 and the opener plugin
from 2.7.1 to 2.7.2 together with their JavaScript packages. The
[notification release](https://github.com/tauri-apps/plugins-workspace/commit/4356356dab3b87faffcc2f0fc62aec23aede78cc)
keeps its Linux D-Bus connection open, and the
[opener release](https://github.com/tauri-apps/plugins-workspace/commit/1ab930465f43fc4574ce71ed2bda57b1f80a802b)
moves blocking file-reveal calls to a dedicated thread. Both still use zbus 5.

The reviewed Linux dependency graph retains `zbus` 5.16.0, `notify-rust` 4.18.2,
`secret-service` 5.1.0, `zbus-secret-service-keyring-store` 1.0.0 and `keyring`
4.2.0. The three fresh RustSec records still classify the notices as
`unmaintained` and list no patched versions. Only the two plugin versions in
the guard's reviewed inventory change; the 17 November deadline, advisory
classification checks, exact dependency checks and exception list stay intact.

Future JavaScript and Rust plugin updates must be reviewed together. A changed
dependency must trigger this review again; do not remove the version guard or
extend the deadline to accommodate an automated dependency PR.

## Enforcement

### Dependency review on 2 November 2026

Both the Rust and JavaScript notification packages move to 2.8.0. Upstream adds
Android chronometer options and updates `rand` to 0.10; the locked Linux
`notify-rust`, zbus and Secret Service versions above remain unchanged. The
[upstream changes](https://github.com/tauri-apps/plugins-workspace/blob/main/plugins/notification/CHANGELOG.md)
do not replace the retired zbus 5 dependency path. The exact-version guard now
accepts this reviewed notification version; its advisory checks, exception list
and 17 November deadline are unchanged. This review does not claim new hardware
acceptance or removal of the existing retirement deferral.

### Dependency review on 13 November 2026

Released [`notify-rust` 4.19.0](https://crates.io/crates/notify-rust/4.19.0)
migrates its Linux notification transport to zbus 6; the lockfile selects zbus
and zbus_macros 6.3.0 for that path. Tauri notification 2.8.1 and opener 2.7.3
still declare zbus 5, as does the unchanged Secret Service keyring backend.
The exact inventory therefore requires **both** 5.16.0 and 6.3.0 copies of zbus
and zbus_macros. It rejects missing, duplicate, changed-version and changed-source
copies. This does not remove or broaden the zvariant retirement exceptions.
The three current RustSec records still report unresolved informational
retirement only; their classification/remediation checks and the **17 November
2026** deadline are unchanged. Required Linux builds and security checks qualify
the combined graph; this review does not claim a physical notification or
credential-store migration test.

### Explicit exception review on 18 November 2026 (UTC)

The original 17 November deadline was reached; the
[18 November Cargo Deny failure](https://github.com/victron-venus/inverter-desktop/actions/runs/44236253143/job/134575006142)
reported that expiry. The user then explicitly approved a narrow exception
through **1 December 2026 at 00:00 UTC** and a beta release. This is a new human
review decision, not an automatic renewal or a dependency-update exemption. It
allows the beta to proceed only after the existing release checks succeed; it
does not establish stable-release or runtime-migration acceptance.

The RustSec records were rechecked at 06:36 UTC on 18 November against
[advisory-db revision `233155b4025b854c68a4b199c0e32d7fd53291a2`](https://github.com/RustSec/advisory-db/tree/233155b4025b854c68a4b199c0e32d7fd53291a2).
All three still identify their original packages as informational `unmaintained`,
with no CVSS, vulnerability aliases, categories, withdrawal or available patched
or unaffected versions. This evidence supports only that unchanged classification;
it does not promise security fixes for the retired zbus 5 branch.

The released dependency paths were reviewed again. Tauri
[notification 2.8.1](https://crates.io/crates/tauri-plugin-notification/2.8.1/dependencies)
and [opener 2.7.3](https://crates.io/crates/tauri-plugin-opener/2.7.3/dependencies)
still require zbus 5. The newer released
[Secret Service 5.2.0](https://crates.io/crates/secret-service/5.2.0/dependencies)
and [keyring store 1.0.1](https://crates.io/crates/zbus-secret-service-keyring-store/1.0.1/dependencies)
also retain that dependency, so there is no complete released retirement path.
Those newer versions are not adopted or admitted by this exception: the existing
locked Secret Service 5.1.0 and keyring store 1.0.0 remain mandatory. A separate
runtime migration still needs Linux Secret Service key continuity, notification
race/delivery coverage and the other platform checks below. Continuing to use
retired dependencies remains the accepted, time-limited risk.

### Explicit exception review on 6 December 2026 (UTC), deadline 2 March 2027

The 1 December 2026 deadline was reached and the guard failed closed again, so
`check-5 / Cargo Deny Check` rejected every run with `RustSec deferral rejected:
zbus retirement deferral expired at 2026-12-01`. The user then explicitly approved
extension **through 2 March 2027 at 00:00 UTC**. This is a new human review
decision, not an automatic renewal.

The retirement path was rechecked on 6 December 2026 and is still incomplete:

- `tauri-plugin-notification` 2.8.1 (latest stable) still depends on `zbus ^5`;
- `tauri-plugin-opener` 2.7.3 (latest stable) still depends on `zbus ^5.9`;
- `zbus-secret-service-keyring-store` 1.0.1 (latest) still depends on
  `secret-service ^5` and `zbus ^5`, so `keyring` 4.2.0 (latest) has no
  maintained Secret Service backend on zbus 6;
- `secret-service` 6.0.0 exists (released 2026-11-22) but nothing in the reviewed
  graph can consume it yet.

The locked graph is therefore unchanged: `zbus` 5.16.0 and 6.3.0, `zvariant` and
`zvariant_derive` 5.12.0, `zbus_names` 4.3.2, `secret-service` 5.1.0, keyring
store 1.0.0, `keyring` 4.2.0 and `notify-rust` 4.19.1 (reviewed again on
22 December 2026) remain exact and mandatory.
Only the deadline changes. The advisory classification/remediation checks, the
exact-version and multiplicity checks, registry sources, the two unrelated ignores
and both Cargo Deny configurations are untouched, so any dependency, advisory or
configuration drift still fails before the new deadline.

Only the guard's expiry changes. Its advisory IDs and classification/remediation
checks, exact versions, registry sources and multiplicity are unchanged, including
both required zbus/zbus_macros versions. The two unrelated existing ignore entries
(`RUSTSEC-2026-0192` and `RUSTSEC-2024-0370`) and both Cargo Deny configurations are
unchanged. All four Cargo Deny checks, their fresh database snapshot, cargo-audit
and the release gates remain enabled. Any change to the guarded advisory
classification/remediation, dependency inventory or exception list still fails
before the new deadline; reaching the deadline fails even if all other inputs
remain unchanged. Another extension requires a new explicit review
and decision and must not happen silently.

### Dependency review on 22 December 2026 (UTC)

The application dependency update moved `notify-rust` from 4.19.0 to 4.19.1 and the
guard failed closed as designed with `RustSec deferral rejected: Review deferral
after dependency change: notify-rust@4.19.0`. The patch release was reviewed rather
than excluded:

- its manifest still declares `zbus = { version = "6", … }`, so the Linux transport
  keeps the same maintained zbus 6 path, and the lockfile still selects `zbus` and
  `zbus_macros` 6.3.0 for it;
- upstream changes are the `fix(zbus): do not lose signals while waiting for an
  action` fix, a replacement of deprecated `zvariant` types, `futures-lite` 2.7 and
  `mac-notification-sys` 0.6.16;
- every other guarded parent is untouched: `zbus` 5.16.0 still arrives through
  `tauri-plugin-notification` 2.8.1, `tauri-plugin-opener` 2.7.3 and
  `secret-service` 5.1.0 with keyring store 1.0.0.

Only the reviewed `notify-rust` patch level changes; the exact-version table records
4.19.1, and the deadline, advisory classification/remediation checks, exception list
and both Cargo Deny configurations are unchanged. This review does not claim a
physical notification delivery test.

[`scripts/check_rustsec_deferrals.py`](../scripts/check_rustsec_deferrals.py) is the
single source of the deadline and exact reviewed dependency versions. Cargo Deny
CI fetches the current RustSec database, runs this guard, and then runs all four
normal checks against the same offline snapshot. The guard fails if:

- the UTC deadline is reached;
- any reviewed package or parent dependency changes version, source or multiplicity;
- one of the three advisory records disappears or changes ID, package,
  informational classification, security metadata or available remediation;
- either Cargo Deny configuration broadens or drops the reviewed exception list.

Every other advisory, license, source and banned-package rule continues to apply.
The separate cargo-audit job also remains enabled. Guard failures cannot be
overridden by a successful SARIF upload or report generation.

Run the same guarded check locally from the repository root:

```sh
cargo fetch --locked --manifest-path src-tauri/Cargo.toml
cargo deny --manifest-path src-tauri/Cargo.toml --config src-tauri/cargo-deny.toml fetch all
python3 scripts/check_rustsec_deferrals.py
cargo deny --offline --locked --manifest-path src-tauri/Cargo.toml --config src-tauri/cargo-deny.toml check advisories bans licenses sources
```

## Removing the deferral

Upgrade the notification, opener and Secret Service dependency paths together
once compatible maintained releases are available. Keep any Tauri JavaScript
and Rust plugin versions compatible. Verify existing Linux Secret Service keys,
notification delivery, file reveal, the Apple trust regressions and the native
desktop/mobile CI matrix. Then remove the three ignore entries and the temporary
guard after a fresh Cargo Deny scan succeeds without them. Do not silently extend
the deadline when an upstream release is still pending; an extension needs the
same explicit review and recorded evidence as the 2 March 2027 decision above.

## QUIC transport patch levels

The app and Home Assistant worker lockfiles retain `quinn-proto` 0.11.19 and
`quinn-udp` 0.5.16. These address the client Retry-token and stream-limit issues
([RUSTSEC-2026-0524](https://rustsec.org/advisories/RUSTSEC-2026-0524.html),
[RUSTSEC-2026-0523](https://rustsec.org/advisories/RUSTSEC-2026-0523.html)) and the
receive-loop issue ([RUSTSEC-2026-0538](https://rustsec.org/advisories/RUSTSEC-2026-0538.html)).
Preserve these minimum patch levels when regenerating either lockfile. The
required audit continues to reject vulnerable dependencies.

## zbus security patch (RUSTSEC-2026-0724)

RustSec published [RUSTSEC-2026-0724](https://rustsec.org/advisories/RUSTSEC-2026-0724.html)
on 26 December 2026. An unknown message header can stop zbus from reading its
D-Bus connection. The patched ranges are `^5.19.1` and `>=6.9.0`.

On 28 December 2026 the lockfile was refreshed to `zbus` and `zbus_macros`
5.19.1 and 6.9.0, with the zbus 5 path using `zvariant` and `zvariant_derive`
5.15.1, `zvariant_utils` 4.2.0 and `zbus_names` 4.3.5. The exact reviewed
inventory in `scripts/check_rustsec_deferrals.py` records these patch levels.
The three unmaintained-crate deferrals and the two unrelated ignores are
unchanged, and no new advisory exception was added.
