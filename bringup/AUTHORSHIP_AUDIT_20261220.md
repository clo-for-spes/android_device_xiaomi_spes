# Local commit authorship audit, December 20

Authenticated GitHub identity: Sehraan (Sehraan Manzoor).
Author and committer email: 93523756+Sehraan@users.noreply.github.com.

Audited 101 local source commits in 14 repositories. Reattributed 18 commits
and preserved 83 already matching commits. Commit messages, dates, parent
ordering and source trees were retained. Upstream commits and remote refs
were not changed. No push was performed.

RBE changes were explicitly excluded. Existing build/make and build/soong
commits, remoteexecution client binaries, host setup and credentials were
not committed or modified by this task. Existing RBE commits were not removed.
Git user.name/user.email were set locally for the audited source repositories;
global Git configuration was not changed. The token was used only to identify
its GitHub account; no token is stored in these files or repository config.

All 1126 existing repo project worktrees passed a tracked/untracked status
scan with no outstanding changes before adding this audit. Local-manifest
copies under bringup match the active .repo/local_manifests files. Generated
ROM ZIPs, logs and host-only scripts outside project worktrees are not source
commits. Current deliverables and their source changes were already committed.

Each changed repository has a refs/backup/spes-authorship-* ref to its
previous HEAD. Exact old/new commit mapping is in AUTHORSHIP_AUDIT_20261220.json.
These backups intentionally retain original metadata for recovery. Historical
commit IDs in earlier engineering logs refer to their pre-audit history.

| Repository | Audited | Reattributed |
| --- | ---: | ---: |
| device/xiaomi/spes | 74 | 0 |
| device/xiaomi/sm6225-common | 7 | 7 |
| hardware/xiaomi | 1 | 1 |
| hardware/qcom/display | 1 | 1 |
| kernel/xiaomi/sm6225 | 3 | 0 |
| vendor/xiaomi/spes | 1 | 1 |
| vendor/xiaomi/sm6225-common | 2 | 2 |
| frameworks/base | 1 | 1 |
| system/core | 1 | 1 |
| system/zygote | 1 | 1 |
| packages/modules/Connectivity | 6 | 0 |
| packages/modules/Bluetooth | 1 | 1 |
| hardware/interfaces | 1 | 1 |
| system/bpf | 1 | 1 |
