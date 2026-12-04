# 冻结快照与当前项目精确差分

冻结提交：df4aa7a9ae4252edb01666f34acde6a3747ab431
当前提交：8d71ceac715782d38895968f6f1f3909d35ed74f
冻结文件 16181；当前 HEAD 文件 16214；A/M/D = {'A': 36, 'M': 21, 'D': 3}
差异文件 60；当前存在字节 39784600。

## 已提交差分

- M PUBLICATION_MANIFEST.json (14355989 bytes, SHA256 fb4e7ddff394dacad568f1e9805cce14159334e4d8ff39b88e188c504c999b08)
- M README.md (18423 bytes, SHA256 d60a2eb7f2f9a1c3e1c932812b31a990156e6d48472a8ee11a51cd3024dc7ca8)
- M animations/action-contract.json (1810065 bytes, SHA256 5ecf549d7a7911018f1d29921645d96cc2c03c14b2e317ccb13ca4ee6dca32aa)
- M delivery/accepted-assets.json (279829 bytes, SHA256 83bfc8ba01c6acd39315130fb814305aa3640df8892c083f79ca7000d33325a2)
- M delivery/uncompleted-assets.json (171227 bytes, SHA256 12d9461827913d3fb0055659c84d6cc2dcb4a70ba3704a2bb78a69d1f15c2fbf)
- A docs/PRIVATE-MIGRATION-20261203.md (12536 bytes, SHA256 32555cf6959862386986d0b658d44a64b136cd4e8e7912bba190f049e678747f)
- M docs/PUBLICATION_STATUS.json (1857 bytes, SHA256 91e1537d895971e7acfbc09ad2766355977e1bc26c413b760444a30b12c80e25)
- M docs/actual-reference-inputs-20261127.md (548682 bytes, SHA256 63f6b6b3d2b25c713fd290f39d3c34ece9f65bccaf9a517f8bafd5cedf3c9a27)
- M docs/current-delivery-status.md (7969 bytes, SHA256 527f893f2d20067f7f34d31cbe9664b54b37c59365229a61a26bed24fbdde592)
- M docs/production-progress.md (4483 bytes, SHA256 67855a20dedd69b7b32dabadc93a3e58671a51383e0e67c672e49fd75049258c)
- D handoff/GITHUB_CHECKPOINT_20261203.md
- D handoff/github-checkpoint-c-originals-20261203.json
- D handoff/github-checkpoint-files-20261203.json
- A migration-recovery-20261203/codex-cache-audit/history-before-png-validation/4d91c0c6fba2f8fb-exec-28c78c17-f533-49c8-b6af-e3368d262ccf.png.origin.before-png-validation.json (6946 bytes, SHA256 d2ff7ff6f20ccbc022aa098d77839968cae42fdb29e4af9e2e3d7873111e668c)
- A migration-recovery-20261203/codex-cache-audit/history-before-png-validation/README.md (668 bytes, SHA256 aaf4896bcf12d37d21252b84158c0ed565afccaa67beaba67a0a8c855a8b1d41)
- A migration-recovery-20261203/codex-cache-audit/history-before-png-validation/audit_project_codex_cache_migration_20261203.before-png-validation.py (17641 bytes, SHA256 49f2e1e74deaf2d34bdc7257eacfe2c2f819166122c0cde01971072cbfbfe851)
- A migration-recovery-20261203/codex-cache-audit/history-before-png-validation/history-snapshot-manifest.json (3749 bytes, SHA256 4fa0acabf20abb67ec117403bd629e6e4de7d049e881483454c6feb9a52785f5)
- A migration-recovery-20261203/codex-cache-audit/history-before-png-validation/project-codex-cache-audit-owned-files.before-png-validation.json (3307 bytes, SHA256 71948fc11eacf0fb87154cdcc9d519a8e98e3e7c585c8bc53dbd9bc74bfee253)
- A migration-recovery-20261203/codex-cache-audit/history-before-png-validation/project-codex-cache-audit.before-png-validation.json (2612362 bytes, SHA256 ce7094c2e8bec69f49db4846f8e1fa9a16a747887d9a72dde08f232adad91c60)
- A migration-recovery-20261203/codex-cache-audit/history-before-png-validation/project-codex-cache-audit.before-png-validation.md (345314 bytes, SHA256 36283a2cb2e8b6dcabcaaee93a714db8ac4e6cb81e1eaf2cedf20d6c2c28b258)
- A migration-recovery-20261203/codex-cache-audit/history-before-png-validation/verify_project_codex_migration_bytes_20261203.before-png-validation.py (7203 bytes, SHA256 ed3746bd799b9f1fca2ad746f8092902542963535cf225619721cafca37d2e9b)
- A migration-recovery-20261203/codex-cache-audit/project-codex-cache-audit-owned-files.json (8141 bytes, SHA256 4cf304ed214b2d50ca0d55dd66896e3f3faf9555a9e87b70e1c3097ed4713d69)
- A migration-recovery-20261203/codex-cache-audit/project-codex-cache-audit.json (3053987 bytes, SHA256 1a6a862150ca1333f0d4eedd91641a257a2533ed97160cfc7c14b0d9155722d1)
- A migration-recovery-20261203/codex-cache-audit/project-codex-cache-audit.md (371355 bytes, SHA256 f7916fccbd29c3c803d0f412fbb6e8fbe3bb6c52ec497f651f8cc2a1d368111b)
- A migration-recovery-20261203/codex-cache-audit/project-codex-png-validity.json (425955 bytes, SHA256 3ad1601efb0f9a1424940d853d2d7954fc950b87b580e3bbd6cd833b7980566a)
- A migration-recovery-20261203/corrupt-codex-cache-evidence/4d91c0c6fba2f8fb-exec-28c78c17-f533-49c8-b6af-e3368d262ccf.bin (1103695 bytes, SHA256 4d91c0c6fba2f8fb1799facbb6555f38fbaf9038bd3e6b04c6efee161b2fb710)
- A migration-recovery-20261203/corrupt-codex-cache-evidence/4d91c0c6fba2f8fb-exec-28c78c17-f533-49c8-b6af-e3368d262ccf.bin.origin.json (8293 bytes, SHA256 c75b4cca8fa9b4e4169d9088756a6294cec04a6dafaecd4d3dcc35d3e2d19b5c)
- A previews/continuation-20261127/character-action-library-v14/index.html (345101 bytes, SHA256 20e271948561b5c5ec15227a2e8a3d5ed2b709e3e948cb3e1559bfde62d9afda)
- A previews/continuation-20261127/review-dashboard-v9/index.html (7758 bytes, SHA256 9f9cc2830963b06ebb1d512cb04d89a0bf86770ce6ed3afdffc6660c508b45f9)
- A qa/continuation-20261127/batch-file-check-v30.json (171460 bytes, SHA256 39c66229ef4f01502a92a815bdd37a08508375718df781f96ac27bcd75c6a5b8)
- A qa/continuation-20261127/migration-integrity-20261203-v1.before-name-correction.json (1841091 bytes, SHA256 a0acd9662398014d220e152a12dbd084ef41953fcea118e59eb2236217042936)
- A qa/continuation-20261127/migration-integrity-20261203-v1.before-name-correction.md (3751 bytes, SHA256 eb54b71e7175cd3fa776ad42484310046fbafcb615ef50302db620bba7c3a7b2)
- A qa/continuation-20261127/migration-integrity-20261203-v1.json (1841236 bytes, SHA256 ebd39402a283f098d7cd0f71fa08f14780391d838671f3a312a8e96682e74c69)
- A qa/continuation-20261127/migration-integrity-20261203-v1.md (3875 bytes, SHA256 6b689f7d6c414abdb519d80c1b2a783e546271288536fa56db351bfd2f0a3b03)
- A qa/continuation-20261127/migration-scope-audit-20261203-v1.json (796 bytes, SHA256 f88130802204778b48a7d50b190e5ea43b4242528f868c824c229535bc9259be)
- M qa/current-delivery-audit.json (181937 bytes, SHA256 817b0a52de4ea3a3e80bff55a92e054b4d7c18bec3c5314c150176d3dece7f59)
- M qa/delivery-file-audit.json (286778 bytes, SHA256 7f5ad75d15556c6683c2c7a5f8586c24a4ec48f7138f42c61c084f1738565856)
- M qa/project-progress-latest.json (2565 bytes, SHA256 4e90693e1001c60fddff2b27d4b7d3714e478303718d3ec3270a58040a275bba)
- M qa/ui/state-layout-acceptance.json (178767 bytes, SHA256 5b2ce9ba5a7360993b55372431b0644cf2e104e6906f812c1b0a2a4cb458dabf)
- M records/art-inventory.json (2885921 bytes, SHA256 22facff02b22d47abe5b8440a630ed7466cb775b06b7d2fbb4d2a50c6d6788c8)
- M records/character-actions.csv (310408 bytes, SHA256 064bae7c7907e1f03ef06699bd731c47138ca3d4a850d71cfcf47d9a42408032)
- M records/character-master-coverage.json (76984 bytes, SHA256 c646348846854b04623e411b77d18c9f60c5ff1d419782d9640a54f1d3762c7a)
- A records/continuation-20261127/PRIVATE-MIGRATION-20261203-authorization.json (1171 bytes, SHA256 08f8fbb4c91b81c75601d1e1bca315998e431a8bfb9d412a1a9264af1b34638f)
- M records/continuation-20261127/actual-reference-inputs.json (1278114 bytes, SHA256 811be423f4011ea5d703ff8fb4df0bdc93cab595a114ab9b09e112cc0b3231da)
- A records/continuation-20261127/character-action-library-v14.json (368068 bytes, SHA256 1d435ebad9ec456d3a0c7a7373a3743e3512907245214ef4977854786add7665)
- A records/continuation-20261127/checkpoint-private-migration-20261203-all-owned-files.json (286843 bytes, SHA256 fa69ce9dd181ab2e603e876ab0e80041b01e8ae51382653243149708f777d769)
- A records/continuation-20261127/publication-status-before-private-migration-20261203.json (1061 bytes, SHA256 b95949d021d8ee194c18820fc37fa25f9bb939c8e8c053a3e588adb2fee234e0)
- A records/continuation-20261127/review-dashboard-v9.json (14929 bytes, SHA256 588028f7d8cd48205245e777910c60869a1b6f51def368191576004258a3581d)
- M records/image-provenance-index.json (4321016 bytes, SHA256 4186fb23de425d7177adff84dc7afc72e8f6814d726de63d3d03c638e5d2d68b)
- A records/migration-20261203/ignored-files-disposition.json (41129 bytes, SHA256 a3c6deb14dcea52ef7c232becf179b5698e54e1c9666ad9e7cbacc4d5ed65bdc)
- A records/migration-20261203/runtime-dependency-inventory.json (16349 bytes, SHA256 0fd8994807766258abfb59949a23a7f2089dabba263cad38b4b3d6dd5c18a07f)
- A scripts/audit_project_codex_cache_migration_20261203.py (20076 bytes, SHA256 920fea71a8554ec7e44ebcfc55eb0f0ed0f49137ba860014de789a835b03e28d)
- A scripts/migration_integrity_20261203_v1.py (23171 bytes, SHA256 8f7770333a5c3aef3864814d00113db903efd00fb20cd23cb40787b1184364f9)
- M scripts/prepare_checkpoint_scope.py (6249 bytes, SHA256 12d47603fcac64a2dc3231f4d4528a27f54b2c0a88eb4d07f3c988e0f9165237)
- A scripts/push_private_migration_ancestors.py (5989 bytes, SHA256 6566424011ed66ee331e766dd4aac5380220fd8b6031d081f6f244f3961592e7)
- M scripts/refresh_continuation_docs.py (25830 bytes, SHA256 f67770876b4f3878926176469e0746b38431701c0c17d8a6573f73214406354b)
- M scripts/refresh_publication_manifest.py (26438 bytes, SHA256 f55e4947351f69410484345ad1e969b5dedcb9fc46f52ad8ea919f90b58dee9b)
- A scripts/validate_project_codex_png_integrity_20261203.py (15676 bytes, SHA256 0f3e5eb8e5d71c0f8c69c019fb845506f3e5015a520c5f75cafe7b5893874bf5)
- A scripts/verify_migration_restore.py (6510 bytes, SHA256 4e304e70271af8b628d62acdc00ee370e67d95276040a95c66cab0989b5dd6de)
- A scripts/verify_project_codex_migration_bytes_20261203.py (7877 bytes, SHA256 67a5c9c12c6de320b962131bcfd7d3cc86acc255662f8e474be923f07177412b)

## 当前未提交文件

-  M docs/PRIVATE-MIGRATION-20261203.md (12536 bytes, SHA256 32555cf6959862386986d0b658d44a64b136cd4e8e7912bba190f049e678747f)
-  M scripts/push_private_migration_ancestors.py (5989 bytes, SHA256 6566424011ed66ee331e766dd4aac5380220fd8b6031d081f6f244f3961592e7)
- ?? scripts/migration_ssh_tcp_connect.py (2290 bytes, SHA256 e8b93b80ee6238be5872f1baee59993d06fa7e02edc42a01453294685ae5cd96)
