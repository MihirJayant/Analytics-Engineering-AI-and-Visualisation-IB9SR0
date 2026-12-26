# What I found and what I decided

The step numbers are the steps in notebook 01.

| # | What I found | Step | What I do | Why |
| --- | --- | --- | --- | --- |
| 1 | 60 loan rows are exact copies | 2 | keep each loan once | a loan that counts twice makes the branch totals too high |
| 2 | 24 members are exact copies. 8 more differ only in date style and small letters | 3 | clean the format first, then remove copies. 832 rows become 800 | with two formats, 8 members would stay in there twice |
| 3 | 23 spellings for 8 branches | 4 | remove spaces, use capital letters | one branch would be three bars in a chart |
| 4 | 19 spellings for 5 categories, 15 for 5 age bands | 4 | list them all in one settings file. A new spelling becomes "Unknown" | then I see a new spelling, and it doesn't make a new group |
| 5 | postcodes are personal data | 4 | keep only the first half | no question needs the full one, and it points to where a person lives |
| 6 | 72 costs have a pound sign, 24 are blank | 5 | remove the sign, leave blanks empty | I don't want to make up a price |
| 7 | three date styles, and slash dates are day first | 6, 7 | read each style. If a date can't be read, stop | a wrong date changes late days and fines, and nobody would see it |
| 8 | 12 loans came back before they were lent | 9 | keep them, but not in the late figures | the loan is real, only its return date is wrong |
| 9 | 60 loans by unknown members, 30 loans of unknown items | 9 | keep them with an "Unknown" label | the loan happened, so the branch total should count it |
| 10 | 210 loans are before the member joined | 9 | keep and flag | it is probably the join date, but this file can't prove it |
| 11 | 240 loans have no return date | 10, 15 | use 23 Jan 2026 as today. More than 60 days over = presumed lost | the longest late return was 34 days, so after 60 I don't expect it back |
| 12 | 9 fines don't fit the rule. 3 are 100 times too big, 6 are minus | 12, 15 | fix only these 9 and keep the old value | these 9 follow a clear pattern, so I know the right value |
| 13 | 507 returned loans have a blank fine | 12 | blank means no fine | the rule gives 0 for all 507 |
| 14 | 1,514 loans start while the item is still out. 89 of the loans that are not back are for items that were lent again later | 13, 15 | keep and flag. The 89 say "Check the record first" | the item may be back already, so the branch should look first. The branch needs to take items back before lending, or should not lend them again, as they are not received |
| 15 | 240 loans are not back, but that is only 205 different items | notebook 02, 16 | say loans, and give the cost both ways | if one ID is one item, they cost £3,276.09. If an ID can be several copies, it is up to £3,859.19 |
