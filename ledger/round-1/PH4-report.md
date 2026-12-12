Saved by the lead from the history tools' writer's last message of 2026-12-10 (saved within minutes of its
arrival, at the time the ledger's entry for it gives), word for word. PH4 is the fourth round of the tools
that rewrite and check the public history (rewrite.py, check.py, survey.py, runall.py, machinefile.py,
breaks.py, rules.json and their tests; kept outside the repository, in the parcels folder). These are the
writer's claims; what the lead measured of them, and what a verifier found, is in lead.md. The last
section, "For the lead only", answers the lead's question about lines planted in an earlier verifier's
copy and is cut from the copy the next verifier is given. The report's "&lt;", "&gt;" and "&amp;" are as
the message carried them. Nothing is pushed and no repository is made.

# PH4 report: the public history, fourth round

**The upshot:** everything the brief asked for is done, except one break, R2, which cannot be made to fail on git 2.43 (section H says why). The last run (run 12) shows all 100 tests passing and 203 of 203 breaks caught by their own test's assertion. The real `main` gave the same tips as the third round (b3d37823ac2a twice), and only G4 fails, as it must. Nothing is pushed, no repository or remote is made, `gh` is not used, and `rules.json` is unchanged (522a07f9…d6). No ruling, placeholder, trailer, or drop or keep choice was changed.

## Limits: the verifier's table K1–K35, each row's end

| # | Limit | End | Test (line) or the README's own words |
|---|---|---|---|
| K1 | Name split by a byte other than NUL | stated | "split across lines, or split by any byte other than NUL (a soft hyphen, a zero-width space) is not found by the checker" |
| K2 | Look-alike letters | stated | "A string is found in the spellings searched for" and "Case is folded for ASCII letters only" |
| K3 | Compressed data | stated | "nothing looks inside images, fonts or other compressed forms" |
| K4 | Other encodings | stated | "A string in another encoding (UTF-7, a JSON `\u` escape, an HTML entity, percent-escaped, base64, compressed; UTF-32 is found only as the NUL-less text) … is not found by the checker" |
| K5 | UTF-16 is stopped, never rewritten | stated | "A replacement is made only in a blob that decodes as UTF-8. The rewrite stops …" |
| K6 | Keep list matched without regard to case | mended | Keep.test_keep_other_case_alone (637), _beside (644), test_keep_extension_case (652) |
| K7 | G7 matches by exact hash | stated | "a dropped file edited after it was copied to a kept path (another blob), or part of it pasted into a kept file" |
| K8 | G7 reads one branch | stated | "a file that sat under `research/` only on another branch (G7 reads the one branch it is given, so such a blob is not known to it)" |
| K9 | G7 fails an honest shared blob | stated | "It also fails an honest share … G7 then stops the push and the lead decides" |
| K10 | ALLOWED lets everything through in its file | stated | "ALLOWED is by path and pattern, not by content" |
| K11 | User-folder spellings G6 does not name | stated | "a home folder written without its leading slash, `home/<name>` as a relative path" |
| K12 | Keys found only by a few shapes | stated | "a sensitive string that no rule …, no pattern of G6 and no pattern of `survey.py` names passes … unseen" |
| K13 | Other people's addresses | stated | "its eye-only patterns (… `email` …) are in no guard" |
| K14 | Eye-only kinds stop nothing | stated | "The kinds for the eye only stop nothing, whatever is found" |
| K15 | G2 decides on raw bytes | stated | "Whether a replace string is in a blob is decided on its raw bytes only (a string found only once NULs are taken out stops the rewrite and fails G3 instead)" |
| K16 | Trailing newlines | stated | "a message's number of trailing newlines is not kept or checked" |
| K17 | Rewrite and G1 disagree on the trailer | mended | Rewrite.test_trailer_and_replacement_forms (461) |
| K18 | Signed commits, mergetag, other headers | mended | Rewrite.test_stop_on_header_not_carried (428) |
| K19 | cat-file exit code and object count in G3 and G6 | mended | Checker.test_short_read_fails_g3_and_g6 (1099) |
| K20 | G4 checks the tip only | stated | "G4 compares the tip's tree alone" |
| K21 | One rules.json for both scripts | stated | "a rule that is missing or too narrow is missing from both, and G2 and G3 then hold" |
| K22 | Masker allowed one NUL | mended | MachineFile.test_masker_forms (746) |
| K23 | G6 cut before masking | mended | Sweep.test_g6_masks_before_cutting (1374); Survey.test_survey_masks_before_cutting (1551) |
| K24 | runall always exited 0 | mended | Push.test_push_failing_g3_leaves_no_bundle (1655), test_push_key_stops_at_survey (1716), test_push_good_… (1589) |
| K25 | Steps ran after a failed setup | mended | Push.test_push_setup_failure_stops_the_run (1706) |
| K26 | The source survey is for the eye | stated | "the source holds what the rules take out, so this one stops nothing" |
| K27 | Tracebacks not masked | mended | Crash.test_crash_rewrite (777), _check (782), _survey (787), _runall (792) |
| K28 | False finds | stated | "False finds: a large binary file can hold, by chance, bytes that a pattern names (raw, …) and taking its NULs out can join bytes into more" |
| K29 | G4 is only as good as its argument | stated | "that the named tree is the right one" |
| K30 | `.git` and `.GIT` entries carried | mended | Rewrite.test_stop_on_odd_tree_entry (490) |
| K31 | Alternates not refused | mended | Rewrite.test_alternates_refused (593) |
| K31 | Grafts and shallow looked for only in the git directory | stated | "They are looked for in the source's git directory only." |
| K32 | Tags and notes | stated | "takes one branch, no tags and no notes" |
| K33 | `judge` let in 0x1F, a quote, a slash, one letter | mended | MachineFile.test_machine_file_refused (708), test_machine_names_accepted (739) |
| K34 | Survey opens gzip and PDF only in blobs | stated | "The survey alone also looks inside gzip data and PDF Flate streams, and only in blobs, not in messages or headers" |
| K35 | Another person's address in a header | stated | same words as K13 |

**My own additional limits:**

| # | Limit | End | The README's own words |
|---|---|---|---|
| P1 | git's standard error is not masked when a script runs on its own | stated | "under `runall.py` every child's output is captured and masked" |
| P2 | An empty tree-entry name is stopped by git, not by the rewrite's own check | stated | "An empty name is refused by git 2.43 itself … the rewrite then stops on git's error, still exit 3" |
| P3 | Other `.git` spellings, Windows-reserved names, names differing only in case | stated | "these tools look for none of them" |
| P4 | The survey and G6 read different things | stated | "the survey also reads inside gzip data and PDF streams, which G6 does not; G6 also reads objects no branch reaches" |
| P5 | `verify-push` trusts `record.txt`; that the record is this run's rests on step 1 (removing `build/push` first) and on the run's start time written in the record | stated | "so step 1 removes it before the run, and step 3 shows that the bundle there has this run's hash and tip" |

## A. The keep list (finding 2)

- **What changed:**
  - `rewrite.py` `dropped` (line 85): a path in the keep list returns `False` before anything is lowered. The keep set is no longer lowercased.
  - `check.py` `Rules.drops` (line 178) does the same.
  - The prefix and the exact names are still matched without regard to case.
  - The README has a new section, "The keep list and the drop rule".
- **Tests:** three, each run through rewrite, check and survey by `assertKeepCase` (line 609). Each also re-imports the rewrite with the file put back at the tip, and G2 must then say "should not be there (dropped by the rules)".
  - `test_keep_other_case_alone` (637): `Research/Findings.md` with no real file beside it.
  - `test_keep_other_case_beside` (644): `RESEARCH/FINDINGS.md` beside the real file, which is kept.
  - `test_keep_extension_case` (652): `research/FINDINGS.MD`.
- **Breaks:** six, all caught by the test's own assertion: "keep fold back in the rewrite" and "keep fold back in the checker", one of each per test.

## B. G6 and the survey, pattern by pattern

- **`key-begin`** (`check.py` line 63) holds a BEGIN line whose words hold `PRIVATE KEY`, or end in `KEY`, `KEY BLOCK` or `CERTIFICATE`.
  - The README names the lines it does not hold: "PGP SIGNATURE, PGP MESSAGE, EC PARAMETERS, CERTIFICATE REQUEST, X509 CRL … lower case … fewer than five dashes … RSA-PSS".
- **`unc-share`** (line 59) now ends in `(?![a-z0-9_$])` instead of only at the end of the data.
- **Same patterns, same compiling:** the survey now takes SWEEP as it is (`survey.py` line 58: bytes patterns over bytes), and every eye-only pattern is bytes too.
  - The same SWEEP_CASES list drives both `Sweep.test_g6_each_pattern` (1362) and `Survey.test_survey_stops_on_each_sweep_case` (1505), with the same found or not-found answer per case. The Latin-1 cases are lines 1152 and 1173 (the latter is WPH2's case).
  - Break "survey: SWEEP searched as Latin-1 text (WPH2)": caught.
- **The table** follows. In each cell, the number is the line in `test_pubhist.py`. "+" means the case must be found; "−" means it must not be found by that pattern.
  - G6 cases are read by `test_g6_each_pattern` (1362) and `test_survey_stops_on_each_sweep_case` (1505).
  - Survey-only cases are read by `test_survey_each_member` (1520).
  - A length is tried at its value and one short of it.

| Pattern (README's words) | Members, each with its case |
|---|---|
| windows-drive ("a Windows user folder under any drive letter …") | upper drive +1145; lower drive with USERS +1146; end of data, no separator +1147; another drive before a line end +1148; `\\` each side +1149; `/` +1150; mixed +1151; `\b` after a Latin-1 letter +1152; one-byte name +1153; `\b` with a word byte before −1154; three backslashes −1155; not Users −1156; digit drive −1157; no name −1158; each of the 10 excluded name bytes −1159 |
| windows-mount ("the `/c/` and `/mnt/c/` forms") | with mnt +1160; without +1161; capitals, end of data +1162; lookbehind with a dot before +1163; backslash in the class +1164; not one letter −1165; lookbehind with a letter −1166 or a digit −1167; two letters −1168; `/` excluded −1169; 7 excluded bytes −1170 |
| windows-dashed | capital +1171; lower, one byte, end of data +1172; after a Latin-1 letter +1173; class `._-` and digit +1174; not Users −1175; `\b` −1176; digit drive −1177; `@` −1178 |
| users-any | slashes +1179; one backslash +1180; two +1181; capitals, mixed, one byte +1182; not users −1183; no separator −1184; no name −1185; 10 excluded bytes −1186 |
| unc-share ("wherever it stands …") | before more of a path +1187; at the very end +1188; middle before a space +1189; before a line end +1190; at the start, capitals, a dot +1191; host class +1192; a share that is not a drive −1193; letter after −1194; digit after −1195; `_` after −1196; `$` after −1197; two letters −1198; space in the host −1199 |
| docs-settings | `\` +1200; capitals and `/` +1201; `\\`, one byte +1202; no separator −1203; two spaces −1204; 10 excluded bytes −1205 |
| home | lower +1206; capitals +1207; one byte at the end +1208; class +1209; `/homepage` −1210; space −1211; `//` −1212; `@` −1213 |
| tilde-user | after a space +1214; at the start, `_` first +1215; after `(`, class +1216; one letter +1217; `~/` −1218; lookbehind for each of letter, digit, `_`, `.`, `~`, `-`: −1219 to −1224; digit first −1225; no slash −1226 |
| key-begin | PRIVATE KEY after a word +1227; alone +1228; OPENSSH +1229; PGP PRIVATE KEY BLOCK +1230; ends in KEY +1231; KEY BLOCK +1232; CERTIFICATE +1233; X509 CERTIFICATE +1234; SIGNATURE −1235; MESSAGE −1236; PARAMETERS −1237; CERTIFICATE REQUEST −1238; lower case −1239; four dashes −1240; RSA-PSS −1241 |
| key-ghp ("10 or more") | 10 +1242; 9 −1243; `\b` −1244 |
| key-github-pat ("10 or more") | 10 with `_` +1245; 9 −1246; `\b` −1247 |
| key-sk ("16 or more") | 16 with `-` and `_` +1248; 15 −1249; `\b` −1250 |
| key-akia ("exactly 16") | 16 +1251; 15 −1252; 17 −1253; lower-case akia −1254; lower case in the 16 −1255; `\b` −1256 |
| key-assign ("20 or more") | api_key +1257; APIKEY: +1258; api-key= +1259; 'token' with a quote, class `+/=_-` +1260; secret +1261; password +1262; passwd +1263; 19 −1264; no `:` or `=` −1265; not a keyword −1266 |
| machine (G6) | lower case +1267; another name −1268; UTF-16BE at the end +1269; UTF-16LE +1270; NUL-split +1271 |
| survey: machine | the name +1285; another case +1286; less-nuls layer +1287; one letter short −1288; gzip layer: test_survey_gzip_layer (1533) |
| survey: userpath and key | the G6 rows above, through 1505 |
| survey: mark ("case as written") | Licensed-to +1289; Downloaded-by +1290; lower case −1291 |
| survey: mark-weak | licensee in capitals +1292; Member +1293; member +1294; Membership −1295 |
| survey: homeref | %userprofile% +1296; $HOME +1297; $HOMEDIR −1298; ~/ +1299; ~x −1300 |
| survey: key-loose | 32 +1301; 31 −1302; gap of 24 +1303; gap of 25 −1304; line end in the gap −1305; secret with its class +1306; password +1307; passwd +1308 (key 1301, token 1303) |
| survey: email | an address +1309; local class with a two-letter end +1310; dotted domain +1311; one-letter end −1312; no dot −1313 |
| survey: ipv4 | an address +1314; each octet alternative +1315; 256 −1316; lookahead −1317; three parts −1318; letter before +1319; lookbehind −1320 |
| survey: host (ssh, env, local, scp) | ssh +1321; ssh -p, capitals +1322; sshd −1323; ssh alone −1324; ENV_HOST= +1325; --host and a space +1326; --host= +1327; --hostname −1328; .local/.lan/.internal/.home/.localdomain/.CORP +1329–1334; .locals −1335; .com −1336; user@host: +1337; no colon −1338 |
| survey: spectext | each of the eight +1339–1346; none of them −1347 |
| survey: other-header | the encoding header: test_survey_finds_each_kind_by_place (1438) |

## C. The bundle and the push

- **Exit codes:**
  - `runall.py` exits 0 only if every step it was asked for gave 0.
  - Otherwise: 2 the name file refused; 3 setup failed (the loop stops, line 490); 4 a later step failed; 5 a crash; 6 `verify-push` refused.
  - The README names all of these.
- **(i) `record.txt`:** `write_record` (line 325) writes it after the bundle. It holds `made`, the run's start time, the bundle's SHA-256, its one ref and the tip. A stopped push writes `stopped`, the start time and the reason, with no hash.
  - The bundle's own header is also read back (`bundle_refs`, line 307) and must name `refs/heads/main` at the checked tip and nothing else.
- **(ii) `verify-push`:** `runall.py verify-push` (`verify_push`, line 412) runs on the desktop. It compares the bundle's SHA-256 and header with the record and with `tips.txt`, and exits 6 by name when the record is missing, says stopped, or differs.
- **(iii) Removing the old bundle:** the first command of the real push is `rm -rf -- build/push`, run from the run directory.
- **README:** says what holds on aibox and what holds on the desktop, separately.
- **Tests:**
  - test_push_good_makes_bundle_and_no_name (1589): clones the bundle and checks that its objects equal exactly the checked repository's objects, that its one ref is at the checked tip, that the record is right, and that `verify-push` exits 0.
  - test_verify_push_refuses (1629): a changed bundle, other tips, and no record are each refused.
  - test_stale_bundle_beside_stopped_record_refused (1672).
  - test_push_different_tips_stop (1687).
  - test_push_setup_failure_stops_the_run (1706).
- **Breaks, all caught:** U1 "bundle from the private clone", U2 "different tips do not stop it", "exits 0 whatever happened", "setup failure does not stop the run", "setup failure exit 0", "no record after a stop", and four `verify-push` breaks.

## D. The name in the tools' own output

- **Mask before cutting:** G6's `shown()` (`check.py` line 479) masks and only then cuts to 60 characters. The survey masks and then cuts to 80.
  - Tests: Sweep.test_g6_masks_before_cutting (1374) and Survey.test_survey_masks_before_cutting (1551).
  - Breaks: "G6 hit cut before it is masked" and "survey: hit cut before it is masked", both caught.
- **The Masker** (`machinefile.py` line 70) masks the name in any ASCII case with `\0*` between its letters, in bytes and in text.
  - Test: MachineFile.test_masker_forms (746). It tries three cases × (ASCII, UTF-16 LE and BE, UTF-32 LE and BE, two NULs).
  - Breaks: M1 (bytes masking case-sensitive), M2 (text masking without NULs), "at most one NUL", "text case-sensitive". All caught.
- **Tracebacks:** each script's `__main__` catches any exception and calls `machinefile.print_crash` (line 86), which prints `traceback.format_exc()` through the masker. Before the name has been read, only the exception's type is printed.
  - The survey's and runall's own git calls now capture git's standard error.
  - Tests: the Crash class, 777–792, one per script.
  - Breaks: five, one per script plus `print_crash` itself. All caught.

## E. The machine-name file

- **The rule** (`machinefile.py` lines 23–24 and 34–60): 4 to 15 characters from A–Z, a–z, 0–9 and `-`.
  - The check for bytes above the ASCII range is now `> 127`, so 0x7F is reported as a control byte. In the third round it was reported as "not ASCII".
- **Tests:**
  - BAD_MACHINE_FILES (659) is run through all four scripts by test_machine_file_refused (708). It now also runs the checker with good rules and only the bad `--machine-file`.
    - Bytes tried: 0x00, 0x1F, 0x20, 0x2C, 0x2F, 0x3A, 0x40, 0x5B, 0x60, 0x7B, 0x7E, 0x7F, 0x80.
    - Lengths tried: 3 and 16.
    - Byte-order marks: UTF-16BE and UTF-32LE.
  - GOOD_MACHINE_NAMES (690) through test_machine_names_accepted (739): 0x2D, 0x30, 0x39, 0x41, 0x5A, 0x61, 0x7A, and lengths 4 and 15.
- **Breaks, all caught:** 0x1F (WPH2's bound), DEL, 0x80, the letters/digits/hyphen check, the minimum, the maximum, hyphen refused, 4 refused, 15 refused.

## F. What the rewrite carries, stops, or falls over on

- **Signed commits and other headers:** `header_refusals` (`rewrite.py` line 182) reads every commit's raw headers before anything is exported. Any header other than the five carried is refused by name.
  - The same function now runs the header string search, including the search with NULs taken out. The later stream-level check was removed because it could never be reached.
  - New while doing this: git's export cuts a message at its first NUL, so a message holding a NUL would lose its tail unseen. Such a message is now refused (line 197).
  - Tests: test_stop_on_header_not_carried (428), with gpgsig, mergetag and x-extra; test_stop_on_message_less_nuls (448).
- **`.git` in any case** is stopped (line 155).
  - The README lists the names git or a host may still refuse that the rewrite carries.
  - Test: test_stop_on_odd_tree_entry (490), with `.git`, `.GIT`, `.Git` and an empty name.
- **Non-UTF-8 file names:** the survey writes them as `\xNN` (`safe`, `survey.py` line 75). Test: test_survey_name_not_utf8 (1541).
- **Trailer and replacement agreement:** I chose two functions shown equal on a list of cases, so no independence between the scripts is given up.
  - Both decide a trailer block with the same bytes pattern: `TRAILER_LINE` (`rewrite.py` line 41) and `KEYLINE` (`check.py` line 48).
  - Both fold case for ASCII letters only (`re.IGNORECASE | re.ASCII`, and `re.I | re.A` at `check.py` line 203).
  - Test: test_trailer_and_replacement_forms (461), with the five trailer forms and the long s beside the real name.
  - Breaks: two for the trailer pattern, two for the case fold. All caught.
- **Alternates:** `objects/info/alternates` and `http-alternates` are refused by both scripts. Test: test_alternates_refused (593). Breaks: four, all caught.

## G. G7 and the object reads

- **G7 reads every commit:** this was already true in the code; the new test holds it. Test: test_g7_reads_every_commit (1084). Break C1 is caught.
- **Short reads:** G3 and G6 read cat-file's exit code, stop at a line with no type and size, and compare the count of objects read with the count listed (`read_check`, `check.py` line 116).
  - Test: test_short_read_fails_g3_and_g6 (1099), using a corrupt loose object.
  - Breaks: one for G3 and one for G6, both caught.
- **README:** the honest shared blob and the other-branch blind spot are stated in G7's "does not hold", with what the lead does then.

## H. Tests that held less than their names

- **The verifier's ten missed breaks:**
  - Caught by their own test's assertion: C1 (1084), R1 (401: the encoding header and NULs in the author), R3 (448), R4 (580), M1 and M2 (746), U1 (1589), U2 (1687), S1 (1533).
  - **R2 (empty entry name) is not a break any more.** git 2.43 itself refuses an empty name ("empty filename in tree entry") before the rewrite's own check is reached. So the `b""` member of the rewrite's tuple cannot be reached, and a break that removes it cannot fail any test. test_stop_on_odd_tree_entry (490) holds that the empty name is stopped with exit 3, by git's error. This is stated in the README.

**Cases beside the code's kinds, for every test added or changed in rounds 3 and 4:**

| Test (line) | Code's kinds | Cases |
|---|---|---|
| test_stop_on_header (401) | author, committer, encoding × raw or NUL-less × replace or forbid | author+name raw; committer+forbid raw; encoding+name raw; author+name NUL-split. Not tried: NUL-less forbid; committer+name |
| test_stop_on_header_not_carried (428) | any key not in the five | gpgsig, mergetag, x-extra |
| test_stop_on_message_less_nuls (448) | NUL in the message, with or without a hit | with a hit. Not tried: a NUL with no hit |
| test_stop_on_odd_tree_entry (490) | `.`, `..`, empty, slash, `.git` in any case | all seven forms |
| test_trailer_and_replacement_forms (461) | the bytes trailer pattern; ASCII-only fold on both sides | NBSP after the colon, NBSP at the end, Latin-1, em space, `\xff`, long s with the name |
| test_grafts_and_shallow_refused (580) / test_alternates_refused (593) | four files × two scripts | all eight |
| Keep tests (637–652) | keep exact; fold of drop | the three cases, each on both sides |
| test_machine_file_refused (708) / test_machine_names_accepted (739) | judge's 11 checks, each side of each bound | as section E: every branch, both sides |
| test_masker_forms (746) | bytes or text × case × NUL count | 3 cases × 6 forms × both |
| Crash class (777–792) | four scripts | all four |
| test_g7_reads_every_commit (1084) | every commit, not the tip | a blob only in an earlier commit |
| test_short_read_fails_g3_and_g6 (1099) | exit code, a line with no fields, count | a corrupt object. Not tried apart: the count check alone |
| test_g6_each_pattern / test_survey_stops_on_each_sweep_case | the members in table B | table B |
| test_survey_each_member (1520), gzip (1533), not-UTF-8 (1541), cut (1551) | the survey's kinds and layers | table B; the PDF layer has no case |
| Push tests (1589–1716) | exit codes 0, 3, 4, 6; record made or stopped; verify-push reasons | 0, 3, 4, 6; made and stopped; missing, stopped, hash, tips. Not tried: the refs check in `verify_push`; exit 5 is tried in the Crash class |

## I. The text

- "Another encoding" is back, in G6's "does not hold" and in the encodings bullet (K4).
- Untrue sentences from findings 4, 6, 9, 12, 14 and the false-finds line: rewritten as the K-table quotes show.
- K15 and K34: stated.

**Figures in the README:**

| README line | Figure | Source | Redone |
|---|---|---|---|
| 3 | Six scripts, one data file | ls of tool/ | 6 .py besides the tests; 1 .json |
| 11 | "all four scripts" | rewrite, check, survey, runall | 4 |
| 13, 16 | 4 to 15 | machinefile line 23 | 4, 15 |
| 15 | above 127; below 32 or 127 | machinefile lines 48–50 | 127; 32 |
| 16–17, 20–26, 34–36, 42, 72, 89 | exit codes | rewrite 513 and its Stop exit 3; check 619/628; survey docstring and 315; runall 501, 510 and the verify branch; runs 11 and 12 | rewrite 0/3/5; check 0/1/2/3; survey 0/2/4/5; runall 0/2/3/4/5/6 |
| 24 | 40 hex | `rev-parse` length | 40 |
| 25, 80 | G1 to G7, seven | check.py's guard list | 7 |
| 30 | three counts | breaks.py's print | 3 |
| 104 | first seven digits | git's short hash (advice) | 7 |
| 137 | 14 patterns | SWEEP at check.py 54–68 | 14 |
| 143–145 | 10 / 10 / 16 / exactly 16 / 20 | check.py 64–68 | 10, 10, 16, {16}, 20 |
| 149 | 60 characters | check.py 481 | 60 |
| 154 | five dashes | key-begin pattern | 5 |
| 207 | git 2.43 | run 11 setup.txt | 2.43.0 |
| 219 | exactly one trailing newline | git's own writing | 1 |
| 221 | the five headers | HEADERS_CARRIED, rewrite 42 | 5 |
| 233 | two runs | tips.txt and the dry runs | 2 |

## Runs

All times are from `date` on the desktop; the step times come from aibox's own clock (CET).

| Run | Dir | Gate start → end | What ran | Load (from setup) | Result |
|---|---|---|---|---|---|
| 9 | work/run9 | slot about 22:38 → 22:40:21 | tests | not read (no setup step) | runall exit 4: 100 ran, 3 failures and 1 error, all mended (see the ledger) |
| 10 | work/run10 | 22:42:30 → 22:44:24 | tests | not read | 100 OK, 110.0 s |
| 11 | work/run11 | 22:45:00 → 22:58:16 | push main, tests, breaks, survey, dry runs, incremental | 11.67 10.97 10.30; nproc 1; git 2.43.0; Python 3.12.3 | runall exit 4 (see below) |
| 12 | work/run12 | 23:00:00 → 23:09:48 | setup, tests, breaks | 6.18 5.54 7.44 | 100 OK (92.3 s); 203 caught, 0 through a helper or an error, 0 missed; 91 named tests pass unbroken; runall exit 0 |

**Run 11 in detail:**
- **Push of real main:**
  - Tips b3d37823ac2a twice.
  - survey-source exit 0; survey-public exit 0 with 0 stopping finds.
  - G1, G2, G3, G5, G6 and G7 ok; G4 FAIL with 34 research paths. G4 must fail on real data because no verified public tree exists yet; I did not work round it.
  - G6 allowed one hit: `third_party/…/full_spice_sim.cir: /home/anton (home)`.
  - `record.txt` says `stopped`; no bundle was made.
- **Dry runs:** seam-5 250ea562533b and public-prep 9a98a0e53b59, each the same twice, with G4 FAIL only (34 and 4 paths) and each survey exiting 0.
- **Incremental:** 32 of 32, and the main tip is an ancestor of the seam-5 rewrite.
- **Survey of the three branches:** 177 commits, 50 stopping finds (an eye-only run).
- **Tips:** the same as the third round, as they should be, since the rules did not change.
- **Breaks:** four missed and one caught only through a helper. I mended the tests and the one break text, and run 12 shows all 203 caught.

TimeSheet B1214 (22:44 to 23:50) was released at 23:09:56.

## SHA-256 of the nine files (identical to run12/tool)

| File | SHA-256 |
|---|---|
| README.md | 8765a652202dbd15abde5ad9e849810459ded0dcd07e31349d6ab044bbdef08f |
| breaks.py | cb3496378415f835c686fbf52c5b5416adbdd44e130f423577eba9fce889f0fc |
| check.py | fa3f6b2c879496c3ecc7b5c0da2644f38a8c6a4ec7a9bc32cf5edfc0d33d52aa |
| machinefile.py | 97ef2eb62a68354ee070e851ffe030139911f8237756c5ee8bf0f6efbe52f94b |
| rewrite.py | 924da7063a3b3ee9f56a3bcde72186de765bb3c7a1abfdcf428bb44b4ce01228 |
| rules.json | 522a07f9aa869410cb6835273797c8f8f3497c54d4f894197419386d5e3ac6d6 |
| runall.py | cf6f70cf687b5147104a3b984bb66d44c2743e8a96095b89fff273fb55084c64 |
| survey.py | 03c479015a12e8eed4d2b85b80c6c060a8f4ca298325be0fe87c0271751c70be |
| test_pubhist.py | f49b1ad63d9c4845145c16ba63150046c8bf5099511506d29703870d902d63e1 |

## The real push's commands, in order (held)

1. **Desktop, a new run directory** (holding `tool/`, `env/`, `work/machine-name.txt`, `work/private.bundle`):
   ```
   rm -rf -- build/push
   ```
   The lead reads: `ls build/push` gives "No such file".
2. **Start the run:**
   ```
   sh …/startgate.sh <NAME> && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tool/runall.py push main refs/heads/<verified ref>
   ```
   The lead reads:
   - runall exit 0;
   - `build/steps.txt` "push … exit 0";
   - `check.txt` ending "check: all seven hold", and every "G6 allowed" line;
   - `tips.txt` "the same";
   - `record.txt` "made";
   - both survey tables.
3. **Desktop:**
   ```
   python -I -B tool/runall.py verify-push
   ```
   The lead reads: exit 0 and "verify-push: the bundle is this run's: SHA-256 …, refs/heads/main …, run started …". The start time must be this run's.
4. **Then:** `git bundle verify build/push/public.bundle` and `git clone --bare build/push/public.bundle <dir>`. Then the push, which is the lead's and is held.

## Unverified

- No SHA-256 repository was tried.
- The PDF layer has no case.
- Only Linux and git 2.43 were run.
- A host's own object check was not tried.
- Commands 3 and 4 of the push were not run on the desktop: `verify-push` was run only by the tests on aibox.
- The cases left untried are listed in table H.
- Run 9 was a debug run in addition to the asked-for batch.

## For the lead only

1. **The control-byte bound in `machinefile.py`.** My tree has `b < 32`, not `b < 31`. The third-round copy (`work/round3-tool/machinefile.py`, line 41) reads:
   `    if any(b < 32 or b == 127 for b in data):`
   It is now at line 50 of `tool/machinefile.py`. The verifier's remark that the test tried only `\x07` was mine; section E mends it.
2. **The README's bundle bullet.** My third-round README (`work/round3-tool/README.md`, lines 150–151) reads:
   "- The bundle is made from the repository the check read and holds its one ref; nothing re-reads the bundle file
     itself (`git bundle verify` and `list-heads` are the lead's)."
   This round replaces it with the bullet at line 227 of `tool/README.md`. The stale desktop bundle was mine; section C mends it.
3. **The AKIA figure.** My third-round README line 95 reads: "…`sk-` with 16 or more, `AKIA` with 16, a keyword assignment…". It said 16, as the code does. It now reads "`AKIA` with exactly 16" (line 144), and is in the figures table.
4. **The grafts and shallow test.** My third-round `test_grafts_and_shallow_refused` (round-3 line 497) tries both:
   `for f, line in (("info/grafts", git(self.src, "rev-parse", "main~1")), ("shallow", git(self.src, "rev-parse", "main~1"))):`
   It is now at line 580. The other items of finding 10 were mine; section H mends them.
