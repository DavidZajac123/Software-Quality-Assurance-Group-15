Phase 5 AI Usage

Generative AI was used during Phase 5 of the CSCI 3060U Software Quality Assurance project. Each group member is responsible for documenting their own AI use. Entries are identified by group member name.

[David] Tools used

- Claude (Claude Code, Claude Opus 5.5), 24–29 November 2026.
- ChatGPT (GPT-5.6 Sol), 24–29 November 2026.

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
- re-reading `TransactionFileReader`, identifying its 12 hand-written methods (`read`, `_parse`, `_parse_create`, `_parse_delete`, `_parse_sell`, `_parse_buy`, `_parse_refund`, `_parse_add_credit`, `_parse_end_of_session`, `_check_layout`, `_text` and `_money`), preparing a white-box test plan of 41 test functions collected as 48 pytest tests in 12 pytest classes (one per production method), of which 21 are sufficient for method-by-method statement coverage and 27 are extra boundary, error and partition cases, and, after David's review, writing and running those tests; the tests deliberately read private transaction attributes as white-box checks of the fields the parser extracts, and they do not duplicate transaction validate/apply behaviour or re-test `Money` or `FixedWidthFormat` internals;
- checking every proposal in a temporary scratchpad copy of the repository before it was shown to David, including a scratch-only statement-coverage check written with the Python standard library and used only as a development check (it reported every method-body statement hit in `money.py`, `fixed_width_format.py`, `master_file_reader.py`, `master_file_writer.py` and `transaction_file_reader.py`). For `TransactionFileReader`, Claude's first scratch-copy run gave 4 failures because Claude had not copied `phase4/sample_data`, which some existing tests read; after the scratch setup was corrected the baseline matched the 92 passing tests. This was a test environment/setup issue in the scratch copy, not a test defect or a system defect.

What David reviewed and approved:
- David decided that statement coverage will be measured with PyCharm's built-in Run with Coverage and that neither `coverage.py` nor `pytest-cov` will be added;
- David asked Claude not to settle on `BackEnd._apply_all()` while the course's treatment of loops was unclear, and asked for a closer analysis of `BackEnd.run()`; the path-coverage choice was left open;
- David reviewed and approved the proposed `pytest.ini`, `conftest.py` and `.gitignore` entry, and then the two proposed test files, before Claude wrote each of them;
- David asked for and reviewed the pytest-class refactor of the two utility test files, following the report template's one-pytest-class-per-method convention;
- David reviewed the MasterFileReader test plan and, before approving it, asked Claude to check only the required parts of error descriptions rather than exact wording the design does not prescribe, and to mark the lines-after-END case as an extra interface/robustness test;
- David reviewed and approved the MasterFileWriter test plan, including its distinction between the 4 tests required for statement coverage and the 9 extra tests;
- David reviewed the complete 48-test TransactionFileReader plan, with ChatGPT's review of the private-attribute white-box checks, the blank-line case kept as an extra case rather than a specification requirement, and the additional `_parse` dispatch cases, and then approved writing it;
- David approved each change before Claude wrote it.

What was written into the repository (by Claude, at David's explicit request, after his approval):
- `pytest.ini` (new);
- `phase5/tests/conftest.py` (new; the `write_text` and `make_state` fixtures only);
- `.gitignore` (one line added: `.pytest_cache/`);
- `phase5/tests/unit/test_money.py` (new; later refactored into the pytest classes `TestMoneyParse` and `TestMoneyFormat`);
- `phase5/tests/unit/test_fixed_width_format.py` (new; later refactored into the pytest classes `TestFixedWidthFormatPadRight` and `TestFixedWidthFormatField`);
- `phase5/tests/unit/test_master_file_reader.py` (new; 26 tests);
- `phase5/tests/unit/test_master_file_writer.py` (new; 13 tests);
- `phase5/tests/unit/test_transaction_file_reader.py` (new; 48 collected tests);
- `ai_usage/phase5/README.txt` and `ai_usage/phase5/prompt_response_history.txt` (this record, last updated 29 November 2026), which David reviews before committing.

At David's explicit request, Claude created the local branch `phase5-utilities-tests` from `main` at commit `4832e1f`, staged only the first five files above and made one local commit. At David's request Claude then amended only that commit's message to remove the `Co-Authored-By` trailer. Claude did not push, pull, merge or rebase anything. For all later work Claude performed no Git operations. David handled the Git operations himself, with ChatGPT guidance, for the work that has reached those stages (creating branches, committing, pushing and opening pull requests); the status list below gives the current state of each piece of work, including that the TransactionFileReader tests have not yet been committed. Claude did not stage, commit, push, pull, merge or rebase anything for the TransactionFileReader work.

Status at the time of this update (29 November 2026):
- all of David's assigned Phase 5 test implementation areas are complete: `Money`, `FixedWidthFormat`, `MasterFileReader`, `MasterFileWriter` and `TransactionFileReader`;
- the pytest-class refactor of `test_money.py` and `test_fixed_width_format.py` was committed by David on `phase5-utilities-classes` and has been merged into `main`;
- `test_master_file_reader.py` was committed by David on `phase5-master-file-reader-tests` and has been merged into `main`;
- `test_master_file_writer.py` was committed by David on `phase5-master-file-writer-tests` and has been merged into `main`;
- David updated to the latest merged `main`, which had a baseline of 92 passing Phase 5 tests, and created the branch `phase5-transaction-file-reader-tests`;
- `test_transaction_file_reader.py` exists as an untracked file on `phase5-transaction-file-reader-tests` and has not yet been committed; on that branch the new file gives 48 passed and the full Phase 5 suite gives 140 passed;
- statement coverage has so far been checked only with the scratch-only tracer during development (for `TransactionFileReader`, all 76 method-body lines hit with no misses); the final PyCharm Run with Coverage figures for the report have not yet been collected.

No Phase 4 source code was changed. All of David's tests (`Money`, `FixedWidthFormat`, `MasterFileReader`, `MasterFileWriter` and `TransactionFileReader`) pass, and no test defects or system defects have been found in them.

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
- guide the Git branch isolation of the reader and writer work, including the separate `phase5-master-file-reader-tests` and `phase5-master-file-writer-tests` branches and moving the untracked writer test off the reader branch;
- review the updated `main` baseline of 92 passing Phase 5 tests and guide the start of the TransactionFileReader work on the branch `phase5-transaction-file-reader-tests`;
- prepare the review-first Claude prompt for `TransactionFileReader` and review Claude's complete 48-test plan before David approved writing it, including the private-attribute white-box checks, keeping the blank-line case as an extra case, allowing the additional `_parse` dispatch cases, and avoiding duplicated transaction validate/apply behaviour and redundant `Money`/`FixedWidthFormat` tests;
- review the final TransactionFileReader results, confirm the expected totals (48 and 140 passed), that no Phase 4 source code had changed and that David's assigned Phase 5 test implementation areas were complete, and advise that the report's coverage figures must still come from PyCharm Run with Coverage rather than Claude's scratch tracer.

ChatGPT did not directly modify repository files or Git history. ChatGPT reviewed, advised and drafted prompts and messages; David directed Claude himself and approved every repository change.

Prompts and responses in the history file are summarized rather than reproduced verbatim while preserving the purpose, constraints, affected project areas and substantive AI contribution.

[Raihan] Tools used

- Claude (Cowork in the Claude desktop app), Claude Opus 5.5 and Claude Sonnet 5.5 models, 26–30 November 2026.

Raihan's prompt and response history is recorded in `prompt_response_history.txt`.

[Raihan] Phase 5 ownership

Raihan took the unit tests for `BackEnd` (control), `main` in `backend.py`, `ErrorLog` and `FatalInputError`, the path-coverage suite for `BackEnd._apply_all`, the shared test-report template and the report sections for these methods.

[Raihan] Claude use

Claude assisted with:
- planning the Phase 5 split by Phase 4 ownership and recommending `BackEnd._apply_all` as the path-coverage method (a loop with a decision inside it, V(G) = 3);
- a step-by-step task list for Raihan's part;
- creating the shared test-report template (six sections, each with its table);
- setting up PyCharm and measuring statement coverage with coverage.py in the PyCharm terminal, because Raihan's PyCharm Community edition has no Run with Coverage;
- reviewing Raihan's draft tests for `FatalInputError` and `ErrorLog` and giving corrected code (9 tests in 5 pytest classes);
- the `BackEnd` and `backend.main` tests (16 tests, including 7 path tests that use stub transactions), each run in a scratch copy before Raihan added it;
- pointing out that the course's loop rule needs 0, 1, 2 and M iterations, giving the 8th path test (M = 5), and showing with a mutated loop that only that test catches a loop that stops after two transactions;
- the control flow graph of `BackEnd._apply_all` (6 nodes, 7 edges, V(G) = 3);
- the report content for Raihan's methods (Sections 1 to 4, with the lines each test executes measured by coverage.py) and an updated report draft for the group;
- drafting pull-request descriptions, a review comment on David's TransactionFileReader pull request, and messages to the group. Prompts that only produced such text are not listed in the history file.

What Raihan reviewed and decided:
- Raihan read each test before adding it to the repository himself, ran the tests and coverage in PyCharm, and confirmed the results before each pull request;
- Raihan chose `BackEnd._apply_all` as the path-coverage method and decided to add the M-iterations test;
- Raihan did all Git work himself (branches, commits, pushes, pull requests and his review of David's pull request). Claude ran no Git commands and wrote no files into the repository.

Files Claude assisted with:
- `phase5/tests/unit/test_fatal_input_error.py` (3 tests);
- `phase5/tests/unit/test_error_log.py` (6 tests);
- `phase5/tests/unit/test_back_end.py` (14 tests, 8 of them the path suite);
- `phase5/tests/unit/test_backend_main.py` (3 tests);
- `.gitignore` (`.venv/`, `.idea/` and `.coverage`);
- Raihan's entries in `ai_usage/phase5/README.txt` and `prompt_response_history.txt`;
- outside the repository: the test-report template and draft, and the CFG figure.

Status at the time of this update (30 November 2026): Raihan's 26 tests pass, and with David's tests 141 tests pass on the unchanged Phase 4 code. `backend.py`, `control/back_end.py`, `control/file_set.py`, `utilities/error_log.py` and `utilities/fatal_input_error.py` are at 100% statement coverage. Raihan did not change any Phase 4 source code, and his tests found no failures in his methods.