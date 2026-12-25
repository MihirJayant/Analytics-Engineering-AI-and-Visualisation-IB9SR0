# Test log

| What I tested | How | Where | What it showed |
| --- | --- | --- | --- |
| each small function | 15 tests with small made-up rows | tests/ | all pass. The most useful one checks that 60 days over is still "Overdue" and 61 is "Presumed lost" |
| the full run | 3 tests on a tiny library | tests/test_pipeline.py | 4 loans, 2 late and £4.40 in fines, the same as counting by hand |
| my real data | 50 checks in every run | reports/latest_run.md | 36 pass, 14 warn, 0 fail. The 14 warnings are the problems from notebook 01 |
| same numbers from different code | notebook 01 step 14 against notebook 02 steps 7 to 11 | notebooks | they match, for example 921 late returns, 56 items never borrowed and 240 not back |
| running it again | normal run and full refresh | notebook 02 step 12 | the code of the gold files stays a8cc802396be |
| three bad files | same file again, changed column, new date style | notebook 02 steps 13 and 14 | one was skipped, two stopped the run, gold didn't change |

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
