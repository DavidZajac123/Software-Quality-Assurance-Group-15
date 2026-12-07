Phase 6 AI Usage

Generative AI was used during Phase 6 of the CSCI 3060U Software Quality Assurance project. Each group member is responsible for documenting their own AI use. Entries are identified by group member name.

[David] Tools used

- Claude (Claude Code, Claude Opus 5.5), 2–6 December 2026.
- ChatGPT (GPT-5.6 Sol), December 2026.

David's prompt and response history is recorded in `prompt_response_history.txt`, with a separate record for each tool.

[David] Phase 6 ownership and group context

In Phase 6, Front End B (the replacement Front End supplied by the client) and the group's Python Back End remain separate programs that communicate through text files. Raihan owns the Daily script, and also wrote the Weekly script and the five-day transaction-session data (pull request #30). David owns the Front End B requirement-change support and its tests, and later integration verification and documentation.

The requirement change in David's area is the Account Manager (`AM`) account type. The Back End already accepted, stored and wrote `AM` from Phase 4 (decision B7), but the original Front End B recognised only `AA`, `FS`, `BS` and `SS`.

[David] Claude use

Claude assisted with:
- inspecting the repository and the replacement Front End B, and building and running Front End B's own test suite in a scratch copy (46/46 passed with both the supplied Windows program and a fresh build from the source);
- auditing Front End B for the new `AM` type: identifying the files and methods involved in reading, creating, displaying, permitting and writing account types, the existing tests affected, and how an `AM` account behaved under the existing permission checks;
- searching the repository documents, the AI-usage records of Phases 1 to 5, its saved project memories and its earlier session context for any definition of `AM` permissions, and independently confirming that the available materials defined `AM` as a type but did not define its permissions;
- after the client clarification was recovered, auditing it against the code: identifying the exact files and methods to change, the cases the wording does not settle, the existing tests that could be affected and the new tests needed, and confirming that the Back End needed no change;
- proposing that `isAdmin()` keep meaning `AA` only, with separate `isAccountManager()` and `hasAdminPrivileges()` helpers;
- after David's decisions, implementing the `AM` permission changes on the branch `phase6-frontend-b-am-permissions` in `User.h`, `SessionManager.h` and `FrontEnd.cpp`;
- adding 11 `AM` permission tests to the Front End B test-generator scripts, regenerating the test input and expected-output files from those scripts, and updating the Front End B README with the clarification, the `AM` behaviour, the test count and the Phase 6 assumptions;
- validating the change: the original 48-test suite after the source changes (48 passed, 0 failed), the expanded suite (59 passed, 0 failed), and the expanded suite against the pre-change build (the original 48 passed and all 11 new tests failed);
- restoring generated test files whose only difference after regeneration was their line endings, so that unrelated files were not included in the change set;
- on 6 December, independently verifying David's rerun of the Daily example: the session order, each session's transaction file, the merged file and its final empty `00` record, the new master files (identical to the committed output), and that the Back End's rejection of buyer01's second purchase is the expected cross-session constraint rather than a defect;
- on 6 December, independently verifying the five-day Weekly run (pull request #30): checking that `weekly.sh` reuses `daily.sh` and that each day reads the previous day's master files, checking every session's transaction file and every merged file, recomputing the day-to-day state flow and the final day 5 balances, games and collection by hand, comparing the run with the committed files (identical apart from line endings), confirming that the two Day 3 Back End failures were the intended conflict cases, and confirming that pull request #30 was safe to merge;
- identifying that SEARCH still checked the searching account with `session.isAdmin()`, so admins who sell no games were hidden from account managers, and recommending the one-line change to `session.hasAdminPrivileges()`, with the result-account check `user.isAdmin()` left unchanged, plus one targeted regression test;
- after David made the one-line SEARCH change, adding the regression test `search_account_manager_sees_idle_admin` to `make_search_tests.sh`, regenerating the SEARCH test files from the script, running the full suite (60 passed, 0 failed; against the source before the change, 59 passed and only the new test failed), and updating the Front End B README;
- restoring David's Claude and ChatGPT entries in `prompt_response_history.txt`, which had been dropped from that file when the group's AI records were merged.

What David reviewed and decided:
- David reviewed each report before any change was made, and made the permission decisions himself: `isAdmin()` stays `AA` only; `AM` cannot buy or sell; `AM` has admin privileges for every other established transaction; `AM` may create and delete `FS`, `BS`, `SS` and `AM` accounts but not `AA` accounts; `AM` uses admin-style addcredit; `AM` may refund and list accounts; the self-delete restriction stays; SEARCH is not changed; the Back End is not changed.
- After the Weekly integration review, David decided to correct SEARCH so that an account manager searches with admin privileges, and made the one-line change in `handleSearch()` himself.
- The Account Manager recognition work (display, read, write, the `account-manager` name, create support, the `AM` test account, the create and login tests and the listaccounts expected output) and the listaccounts column-width fix were done by David with ChatGPT's help, not by Claude.

What was written into the repository by Claude (at David's request, after his approval of the plan):
- `phase6/frontend_b/app/User.h`, `SessionManager.h` and `FrontEnd.cpp`;
- `phase6/frontend_b/app/make_addcredit_tests.sh`, `make_buy_tests.sh`, `make_create_tests.sh`, `make_delete_tests.sh`, `make_list_tests.sh`, `make_refund_tests.sh` and `make_sell_tests.sh`;
- 33 generated files under `phase6/frontend_b/app/tests/inputs/` and `tests/expected/` for the 11 new tests, produced by running the scripts;
- `phase6/frontend_b/app/README.md`;
- `ai_usage/phase6/README.txt` and `ai_usage/phase6/prompt_response_history.txt` (this record), which David reviews before committing;
- on 6 December: `phase6/frontend_b/app/make_search_tests.sh` (one new test), the 3 generated files for `search_account_manager_sees_idle_admin` under `tests/inputs/` and `tests/expected/`, and the SEARCH and test-count updates in `phase6/frontend_b/app/README.md`. The SEARCH change in `FrontEnd.cpp` was made by David.

Git operations by Claude in Phase 6: at David's request Claude fetched `origin` and switched to the branch `phase6-frontend-b-am-permissions`, which David had already created from the updated `main`. Claude also refreshed Git's file index and restored the 141 regenerated test files whose content was unchanged (only their line endings differed). Claude did not stage, commit, push, pull, merge or rebase anything; David committed the permission change himself. On 6 December, on David's branch `phase6-am-search-fix`, Claude ran only read-only Git and GitHub commands (status, diff, show, log, a fetch of `origin` and viewing pull request #30), and restored the 20 regenerated SEARCH test files whose content was unchanged (only their line endings differed). It did not stage, commit, push or merge anything.

The permission work found no test defects or system defects. The Weekly integration review on 6 December found one system defect in Front End B: SEARCH hid admins who sell no games from account managers. It was corrected and is covered by a new test. The Back End was not changed.

[David] ChatGPT use

ChatGPT was used during Phase 6 for requirements interpretation, code and test review, debugging guidance, Git workflow guidance, documentation drafting and implementation planning. In particular, ChatGPT was used to:
- review the Phase 6 requirements and help identify David's Front End B responsibilities;
- review the replacement Front End B and its existing test suite, plan its safe import into `phase6/frontend_b/app`, and verify the untouched baseline of 46/46 passing tests;
- identify the new `AM` requirement from the project documents, compare the Phase 4 and Phase 5 documentation to determine what was actually specified about `AM`, and advise against inventing `AM` permissions before a client clarification was found;
- help add the initial `AM` recognition support: display, read and write recognition, the `account-manager` mapping, create support, the `AM` test account, the `AM` create and login tests and the listaccounts expected-output update;
- help diagnose the initial `listaccounts_success` failure caused by `account-manager` being exactly 15 characters wide, recommend widening the type column from 15 to 16 characters, and review the 48/48 result after the recognition and formatting changes;
- help review the Phase 4 design document, the Phase 5 report, the UML diagrams and other project evidence about the Account Manager;
- draft the group message asking whether anyone remembered the missing Account Manager permission clarification, and draft a prompt for Claude to search the repository and history independently for `AM` permission evidence;
- review the recovered client clarification, interpret it conservatively, and distinguish the confirmed requirements from the still-unspecified SEARCH behaviour;
- recommend that `isAdmin()` remain `AA` only and that separate `isAccountManager()` and `hasAdminPrivileges()` helpers be used;
- draft the implementation-audit and implementation prompts given to Claude, and review Claude's audit and implementation results;
- help verify the branch and merge workflow, advise how to commit and push the `AM` permission follow-up pull request, and help draft its description and the Phase 6 assumptions;
- help review the Phase 6 requirements and organize the integration defect report, the user guide, the assumptions and the Weekly verification sections;
- help interpret the Daily integration results independently, identifying the cross-session buyer constraint as expected Back End behaviour rather than a defect;
- help review the Weekly integration result and confirm that the two Day 3 Back End failures were intentional conflict cases;
- help identify the remaining Account Manager SEARCH privilege issue after the Weekly review, and explain that the searching-user check in `handleSearch()` should use `session.hasAdminPrivileges()` instead of `session.isAdmin()` while the result-account check `user.isAdmin()` stays unchanged;
- recommend adding one targeted `AM` SEARCH regression test and rerunning the full Front End B suite;
- help prepare the documentation wording for the Weekly integration verification and the SEARCH integration defect.

ChatGPT did not directly modify repository files or Git history. ChatGPT reviewed, advised and drafted prompts, messages and documentation; David directed Claude himself and approved every repository change.

[David] Account Manager requirement and Phase 6 assumptions

Client clarification (exact wording): "Add a new usertype AM (Account Manager) that cannot buy or sell, but can do any other transaction with admin privileges. Also, Account Managers cannot delete or create admins."

Confirmed client requirements:
- `AM` cannot buy or sell.
- `AM` has admin privileges for the other transactions.
- `AM` cannot create `AA` admin accounts.
- `AM` cannot delete `AA` admin accounts.

Implementation interpretations (Phase 6 assumptions):
- `AM` may create and delete another `AM`, because the client restriction names only admins (`AA`).
- `AM` uses admin-style addcredit, so it may choose the account to credit.
- The existing rule that the logged-in account cannot be deleted still applies.
- SEARCH: at first left unchanged as an assumption, because the SEARCH requirement refers to "administrators" and no source said whether an `AM` counts as one. After the Weekly integration review the group read the clarification's "any other transaction with admin privileges" as covering SEARCH: an `AM` now searches with admin privileges, while only `AA` accounts are treated as administrators who may be hidden from non-administrators.
- The wording of the two new error messages ("Account managers cannot create admin accounts." and "Account managers cannot delete admin accounts.") was chosen by the group; the client did not specify it.

Prompts and responses in the history file are summarized rather than reproduced verbatim while preserving the purpose, constraints, affected project areas and substantive AI contribution.

[Raihan] Tools used

- Claude (Claude desktop app), Claude Opus 5.5 model, 2-5 December 2026, and Claude Sonnet 5.5 for one pull-request description edit on 5 December 2026.

Raihan's prompt and response history is recorded in `prompt_response_history.txt`.

[Raihan] Phase 6 ownership

Raihan took the Daily script (`phase6/scripts/daily.sh`), one complete Daily run
(`phase6/daily_example/`) and the check of Front End B's support for the AM (Account Manager)
account type.

[Raihan] Claude use

Claude assisted with:
- breaking down the Phase 6 handout and David's proposed task split, including defining the Daily
  script's CLI interface (sessions folder, input folder, output folder) so the Weekly script could
  be developed concurrently;
- identifying that AM support in Front End B needed an owner (per Phase 4 README, L1) and retrieving
  the client's AM definition from the 10 November 2026 notes;
- checking Front End B's CLI argument requirements and spotting that `User.h` on main gave AM buy/sell
  permissions without admin privileges, contradicting the client's definition;
- writing `phase6/scripts/daily.sh` (running Front End B per session, saving separate daily
  transaction files, merging them into `merged_dtf.txt` with a single trailing `00` record, and
  invoking the Back End);
- building the example day (six sessions covering create, addcredit, sell, buy, refund, and delete,
  plus a second session testing intra-day credit limits), running it, checking every new balance by
  hand, and running a second day on its output to check the carryover;
- troubleshooting PowerShell's `bash` command defaulting to WSL instead of Git Bash;
- drafting the group updates, the commit and pull-request text, and these AI-usage entries;
- after the Phase 6 merges, checking main: finding that this record had been dropped, reviewing
  David's AM change, building Front End B and running its 11 new AM tests, re-running the example
  day, running an AM session through both programs, and pointing out the SEARCH gap.
- writing `phase6/scripts/weekly.sh` and `phase6/weekly/make_sessions.sh` (22 sessions over five days,
  including AM sessions and a day of conflicting sessions), running the week and checking every day's
  balances by hand.

What Raihan reviewed and decided:
- Raihan wrote and tested `phase6/scripts/daily.sh` and created the test cases in `phase6/daily_example/`
  in his local repository;
- Raihan executed `daily.sh` on his machine via Git Bash, manually verified every resulting account
  balance, and ran a second-day carryover test before opening the pull request;
- Raihan reviewed and merged David's Front End B pull request, reported the `User.h` AM permission
  issue to the group, and wrote the group updates and AI usage logs;
- Raihan performed all Git operations (branching, committing, pushing, and opening the pull request)
  manually.
- Raihan reviewed and merged David's Front End B pull request, reported the `User.h` AM permission
  issue to the group, and posted the group updates;
- Raihan pasted Claude's `weekly.sh` and `make_sessions.sh` into the repository, ran the Weekly script
  with Git Bash and checked that its day 5 files matched Claude's run before opening the pull request;
- Raihan performed all Git operations (branching, committing, pushing, opening and merging the pull
  requests) manually.

Files Claude assisted with:
- `phase6/scripts/daily.sh`;
- `phase6/daily_example/` (the 6 session files, the input master files and the generated output);
- Raihan's entries in `ai_usage/phase6/README.txt` and `prompt_response_history.txt`.
- `phase6/scripts/weekly.sh` and `phase6/weekly/` (the session generator, the five days of sessions
  and their output).

Sanjith used no Generative AI for this project phase.