Phase 5 AI Usage

Generative AI was used during Phase 5 of the CSCI 3060U Software Quality Assurance project. Each group member is responsible for documenting their own AI use. Entries are identified by group member name.

[David] Tools used

- Claude (Claude Code, Claude Opus 5.5), 24–28 November 2026.
- ChatGPT (GPT-5.6 Sol), 24–28 November 2026.

David's prompt and response history is recorded in `prompt_response_history.txt`, with a separate record for each tool.

[David] Phase 5 ownership and group context

In the group discussion, David agreed to take the Phase 5 unit tests for `fileio` and for `Money` and `FixedWidthFormat`:
- `phase4/src/utilities/money.py`;
- `phase4/src/utilities/fixed_width_format.py`;
- `phase4/src/fileio/master_file_reader.py`;
- `phase4/src/fileio/master_file_writer.py`;
- `phase4/src/fileio/transaction_file_reader.py`.

David's Phase 5 work also included preparing the shared pytest configuration used for his current tests.

The rest of the split was proposed by Raihan. Raihan proposed that he would take the control package (`BackEnd`), `main` in `backend.py`, `ErrorLog` and `FatalInputError`; that `BackEnd._apply_all` be used as the group's path-coverage method; that he would create the shared test-report template; and that he could take `state` from Sanjith to balance the workload. Raihan also stated that limitations L2 and L3 should be fixed during Phase 5 after the failing tests are first recorded, and reminded the group that expected values must come from the specification and design rather than from the program's current output.

David replied that he would likely be out for much of the day and would try to get the updated `main` merged by the end of the day, that the proposed split looked good, and that he would take `fileio` and `Money`/`FixedWidthFormat`. David did not decide the path-coverage method or whether L2 and L3 will be fixed; those were Raihan's proposals to the group.

In David's own work with Claude and ChatGPT, both `BackEnd.run()` and `BackEnd._apply_all()` were analysed as possible path-coverage methods. Whether the course's definition of full path coverage counts exception paths, and how it treats loops, was identified as uncertain, and no final path-coverage choice was made in that work.

[David] Claude use

Claude assisted with:
- a read-only Phase 5 readiness audit of the merged Phase 4 repository: the methods requiring tests, the absence of existing tests, methods that are hard to unit-test, a proposed test-file and fixture structure, a method-by-method statement-coverage plan, known limitations L2 and L3 as test targets, visible source issues, dependency concerns and a suggested division of work;
- analysing candidate methods for the single full-path-coverage method, including `BackEnd._apply_all()`, a path enumeration of `BackEnd.run()` and a comparison with loop-free alternatives, and identifying where the course definition is uncertain;
- proposing the shared pytest setup (`pytest.ini`, `phase5/tests/conftest.py` and a `.gitignore` entry) and explaining each setting, PyCharm test discovery and PyCharm's built-in Run with Coverage;
- analysing `Money.parse`, `Money.format`, `FixedWidthFormat.pad_right` and `FixedWidthFormat.field` and drafting a test-case table and pytest code for each;
- after Raihan shared the report template, refactoring the `Money` and `FixedWidthFormat` tests into one pytest class per production method (`TestMoneyParse`, `TestMoneyFormat`, `TestFixedWidthFormatPadRight`, `TestFixedWidthFormatField`) without changing any test input or expected result;
- re-reading `MasterFileReader`, preparing a white-box test plan for `read_accounts`, `read_listings`, `read_collection`, `_read_lines` and `_check_layout`, and, after David's review and adjustments, writing and running its 26 tests in five pytest classes;
- re-reading `MasterFileWriter`, preparing a white-box test plan for `write_accounts`, `write_listings`, `write_collection` and `_write_lines`, and, after David's review, writing and running its 13 tests in four pytest classes;
- checking every proposal in a temporary scratchpad copy of the repository before it was shown to David, including a scratch-only statement-coverage check written with the Python standard library and used only as a development check (it reported every method-body statement hit in `money.py`, `fixed_width_format.py`, `master_file_reader.py` and `master_file_writer.py`).

What David reviewed and approved:
- David decided that statement coverage will be measured with PyCharm's built-in Run with Coverage and that neither `coverage.py` nor `pytest-cov` will be added;
- David asked Claude not to settle on `BackEnd._apply_all()` while the course's treatment of loops was unclear, and asked for a closer analysis of `BackEnd.run()`; the path-coverage choice was left open;
- David reviewed and approved the proposed `pytest.ini`, `conftest.py` and `.gitignore` entry, and then the two proposed test files, before Claude wrote each of them;
- David asked for and reviewed the pytest-class refactor of the two utility test files, following the report template's one-pytest-class-per-method convention;
- David reviewed the MasterFileReader test plan and, before approving it, asked Claude to check only the required parts of error descriptions rather than exact wording the design does not prescribe, and to mark the lines-after-END case as an extra interface/robustness test;
- David reviewed and approved the MasterFileWriter test plan, including its distinction between the 4 tests required for statement coverage and the 9 extra tests;
- David approved each change before Claude wrote it.

What was written into the repository (by Claude, at David's explicit request, after his approval):
- `pytest.ini` (new);
- `phase5/tests/conftest.py` (new; the `write_text` and `make_state` fixtures only);
- `.gitignore` (one line added: `.pytest_cache/`);
- `phase5/tests/unit/test_money.py` (new; later refactored into the pytest classes `TestMoneyParse` and `TestMoneyFormat`);
- `phase5/tests/unit/test_fixed_width_format.py` (new; later refactored into the pytest classes `TestFixedWidthFormatPadRight` and `TestFixedWidthFormatField`);
- `phase5/tests/unit/test_master_file_reader.py` (new; 26 tests);
- `phase5/tests/unit/test_master_file_writer.py` (new; 13 tests);
- `ai_usage/phase5/README.txt` and `ai_usage/phase5/prompt_response_history.txt` (this record, last updated 28 November 2026), which David reviews before committing.

At David's explicit request, Claude created the local branch `phase5-utilities-tests` from `main` at commit `4832e1f`, staged only the first five files above and made one local commit. At David's request Claude then amended only that commit's message to remove the `Co-Authored-By` trailer. Claude did not push, pull, merge or rebase anything. For all later work Claude performed no Git operations. David handled the Git operations himself, with ChatGPT guidance, for the work that has reached those stages (creating branches, committing, pushing and opening pull requests); the status list below gives the current state of each piece of work, including that the MasterFileWriter tests have not yet been committed.

Status at the time of this update (28 November 2026):
- the pytest-class refactor of `test_money.py` and `test_fixed_width_format.py` was committed by David on `phase5-utilities-classes` and has been merged into `main`;
- `test_master_file_reader.py` was committed by David on its own branch, `phase5-master-file-reader-tests`, and submitted as its own pull request;
- `test_master_file_writer.py` exists as an untracked file on the branch `phase5-master-file-writer-tests` and has not yet been committed;
- the `TransactionFileReader` tests have not been written yet;
- statement coverage has so far been checked only with the scratch-only tracer during development; the final PyCharm Run with Coverage figures for the report have not yet been collected.

No Phase 4 source code was changed. All of David's tests written so far (`Money`, `FixedWidthFormat`, `MasterFileReader` and `MasterFileWriter`) pass, and no test defects or system defects have been found in them.

[David] ChatGPT use

ChatGPT was used during Phase 5 to:
- review the official Phase 5 and Phase 6 requirements with David and summarize their deadlines, deliverables and the instructor's clarifications;
- help prepare the handoff prompt that David gave Claude;
- review Claude's Phase 5 readiness audit, flag the uncertainty of using a loop-containing method for full path coverage, compare `BackEnd._apply_all()` and `BackEnd.run()` as candidates, and recommend keeping the choice provisional until the course's definition is clear;
- review the proposed shared pytest setup and recommend using no extra pytest plugins and PyCharm's built-in Run with Coverage;
- review Claude's proposed tests for `Money` and `FixedWidthFormat`;
- give Git workflow guidance, including keeping Phase 5 work off `main`, using the `phase5-utilities-tests` branch, checking the five-file commit scope, reviewing the branch before pushing, and removing the Claude `Co-Authored-By` trailer in favour of documenting AI use in `ai_usage/phase5/`;
- help draft David's messages to the group about Phase 5 ownership, his availability, the proposed testing split and keeping the path-coverage choice provisional;
- review the pytest-class refactor of the utility tests against the handout and Raihan's report convention;
- review Raihan's `FatalInputError`/`ErrorLog` pull request for compatibility with David's work and confirm the merged baseline of 37 passing tests;
- draft the review-first Claude prompt for `MasterFileReader` and review Claude's test plan and results, including loosening exact error-message assertions;
- explain how to complete Sections 2, 4, 5 and 6 of the shared Phase 5 test report, including using the final PyCharm coverage numbers and not inventing failures;
- draft the review-first Claude prompt for `MasterFileWriter` and review Claude's test plan and results;
- guide the Git branch isolation of the reader and writer work, including the separate `phase5-master-file-reader-tests` and `phase5-master-file-writer-tests` branches and moving the untracked writer test off the reader branch.

ChatGPT did not directly modify repository files or Git history. ChatGPT reviewed, advised and drafted prompts and messages; David directed Claude himself and approved every repository change.

Prompts and responses in the history file are summarized rather than reproduced verbatim while preserving the purpose, constraints, affected project areas and substantive AI contribution.
