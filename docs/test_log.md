# Test log

| What I tested | How | Where | What it showed | What I changed |
| --- | --- | --- | --- | --- |
| each small function | 17 tests with small made-up rows | tests/ | all pass. The most useful one checks that 60 days over is still "Overdue" and 61 is "Presumed lost" | added 2 tests later, for a return on the due date and for the £10 limit |
| the full run | 11 tests on a tiny library | tests/test_pipeline.py | 4 loans, 2 late and £4.40 in fines, the same as counting by hand | added 8 tests later, for example for next month, damaged files and a wrong gold table |
| my real data | 57 checks in every run | reports/latest_run.md | 43 pass, 14 warn, 0 fail. The 14 warnings are the problems from notebook 01 | added 7 checks later: missing rows, dates in the future, negative costs and new membership types |
| same numbers from different code | notebook 01 step 14 against notebook 02 steps 7 to 11 | notebooks | they match, for example 921 late returns, 56 items never borrowed and 240 loans not back | nothing |
| running it again | normal run and full refresh | notebook 02 step 12 | the code of the gold files stays a8cc802396be | nothing |
| three bad files | same file again, changed column, new date style | notebook 02 steps 13 and 14 | one was skipped, two stopped the run, gold didn't change | nothing in the code. After a bad date I run a full refresh, because bronze keeps the bad row |
| next month | a second loans file with an old loan that is back now | notebook 02 step 15, tests/test_pipeline.py | the full refresh stopped with "one row per loan_id" | every file has its own load time now, and the newer row wins |
| a damaged loans file | cut off, no rows, a return year of 2062 | tests/test_pipeline.py | the cut-off file and the wrong year went through as a success | added one check for the number of rows and one for dates in the future. Now all three files stop the run |
| loans or items | counted the different items | notebook 02 step 16 | 240 loans are only 205 different items | I write loans now, and give the cost both ways |

## Checked by hand

| What | How | Result |
| --- | --- | --- |
| L000028 is there twice | Numbers, rows 29 and 30 | the same in every column |
| slash dates are day first | L000205, row 211, 13/01 to 20/01 | 13 can't be a month, and 7 days is right for a DVD |
| M00974 is not a member | searched members.csv | not there |
| fine of L000002 | calculator, 2 x 20p | 40p, the file says 4000p |
| fine of L002111 | calculator, 8 x £1 | £8, the file says -800p |
| I0344 is out twice | Numbers, rows 44, 55 and 113 | lent twice on 4 January, and again on 7 January |
| I0001 was never borrowed | searched loans.csv | no result |
| M00573 has 49 loans | searched loans.csv | 49 results |
| late share | calculator, 921 / 5,748 | 16.0% |


## What went wrong on the way

- VS Code opened my terminal with the environment of another project. The prompt said (xgboost-env) and not (.venv), so I switched back.
- My first full run stopped in gold with a FileNotFoundError. member_activity.sql wasn't in sql/gold. I added the file, deleted the unfinished output and ran it again.
- 28 of my notes said what I expect, but these lines came after the results. I took them out.