Phase 6 - Generative AI use - Group 15 (Raihan Mosharrof, David Zajac, Sanjith Krishnamoorthy)

Each member records their own use under their name in this file and in prompt_response_history.txt.
A member who used no generative AI in Phase 6 adds a separate file, no_ai_statement_<name>.txt,
with a written statement that no generative AI was used in this phase (the handout gives a
grade of zero to submissions with neither).

Prompts and responses in the history file are summarized rather than reproduced verbatim, keeping
the purpose, constraints, affected files and the substance of each AI contribution.

[Raihan] Tools used

- Claude (Cowork in the Claude desktop app), Claude Opus 5.5 model, 2-5 December 2026.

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
- structuring the logic for `phase6/scripts/daily.sh` (running Front End B per session, saving separate
  daily transaction files, merging them into `merged_dtf.txt` with a single trailing `00` record, and
  invoking the Back End);
- designing test scenarios for the example day (six sessions covering create, addcredit, sell, buy,
  refund, and delete, plus a second session testing intra-day credit limits);
- troubleshooting PowerShell's `bash` command defaulting to WSL instead of Git Bash.

What Raihan reviewed and decided:
- Raihan wrote and tested `phase6/scripts/daily.sh` and created the test cases in `phase6/daily_example/`
  in his local repository;
- Raihan executed `daily.sh` on his machine via Git Bash, manually verified every resulting account
  balance, and ran a second-day carryover test before opening the pull request;
- Raihan reviewed and merged David's Front End B pull request, reported the `User.h` AM permission
  issue to the group, and wrote the group updates and AI usage logs;
- Raihan performed all Git operations (branching, committing, pushing, and opening the pull request)
  manually.

Files Claude assisted with:
- `phase6/scripts/daily.sh`;
- `phase6/daily_example/` (the 6 session files, the input master files and the generated output);

