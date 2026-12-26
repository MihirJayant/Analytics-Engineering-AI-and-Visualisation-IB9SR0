# Latest run

Status: success

| Layer | Table | Rule | Bad rows | Action | Result |
| --- | --- | --- | --- | --- | --- |
| bronze | branches | raw file is there | 0 | fail | pass |
| bronze | branches | rows in table = rows in load log | 0 | fail | pass |
| bronze | branches | not fewer rows than I wrote down | 0 | fail | pass |
| bronze | members | raw file is there | 0 | fail | pass |
| bronze | members | rows in table = rows in load log | 0 | fail | pass |
| bronze | members | not fewer rows than I wrote down | 0 | fail | pass |
| bronze | items | raw file is there | 0 | fail | pass |
| bronze | items | rows in table = rows in load log | 0 | fail | pass |
| bronze | items | not fewer rows than I wrote down | 0 | fail | pass |
| bronze | loans | raw file is there | 0 | fail | pass |
| bronze | loans | rows in table = rows in load log | 0 | fail | pass |
| bronze | loans | not fewer rows than I wrote down | 0 | fail | pass |
| silver | branches | one row per branch_id | 0 | fail | pass |
| silver | items | one row per item_id | 0 | fail | pass |
| silver | items | category is a known label | 0 | warn | pass |
| silver | items | replacement cost is missing | 24 | warn | WARN |
| silver | items | replacement cost is not negative | 0 | fail | pass |
| silver | items | home branch exists | 0 | warn | pass |
| silver | members | exact copies removed | 24 | warn | WARN |
| silver | members | join_date can be read | 0 | fail | pass |
| silver | members | same member in another format | 8 | warn | WARN |
| silver | members | one row per member_id | 0 | fail | pass |
| silver | members | age_band is a known label | 0 | warn | pass |
| silver | members | membership_type is a known label | 0 | warn | pass |
| silver | members | postcode is missing | 32 | warn | WARN |
| silver | members | home branch exists | 0 | warn | pass |
| silver | loans | exact copies removed | 60 | warn | WARN |
| silver | loans | one row per loan_id | 0 | fail | pass |
| silver | loans | branch exists | 0 | fail | pass |
| silver | loans | loan_date can be read | 0 | fail | pass |
| silver | loans | due_date can be read | 0 | fail | pass |
| silver | loans | return_date can be read | 0 | fail | pass |
| silver | loans | no date in the future | 0 | fail | pass |
| silver | loans | loan length fits the item type | 0 | fail | pass |
| silver | loans | member is in the member list | 60 | warn | WARN |
| silver | loans | item is in the item list | 30 | warn | WARN |
| silver | loans | returned before it was lent | 12 | warn | WARN |
| silver | loans | lent before the member joined | 210 | warn | WARN |
| silver | loans | lent while the item was still out | 1514 | warn | WARN |
| silver | loans | no return date, but lent again later | 89 | warn | WARN |
| silver | loans | fine blank means no fine | 507 | warn | WARN |
| silver | loans | fine fixed: 100 times too big | 3 | warn | WARN |
| silver | loans | fine fixed: wrong sign | 6 | warn | WARN |
| silver | loans | fine kept: does not match rule | 0 | warn | pass |
| silver | loans | fine excluded: impossible value | 0 | warn | pass |
| silver | loans | fine is between 0 and the cap | 0 | fail | pass |
| gold | fact_loans | one row per loan | 0 | fail | pass |
| gold | fact_loans | same loans as silver | 0 | fail | pass |
| gold | branch_monthly | every branch has every month | 0 | fail | pass |
| gold | branch_monthly | same loans as silver | 0 | fail | pass |
| gold | branch_monthly | same fines as silver | 0 | fail | pass |
| gold | outstanding_items | same open loans as silver | 0 | fail | pass |
| gold | item_usage | same items as silver | 0 | fail | pass |
| gold | item_usage | same loans as silver | 0 | fail | pass |
| gold | member_activity | same members as silver | 0 | fail | pass |
| gold | member_activity | same loans as silver | 0 | fail | pass |
| gold | member_activity | same home loans as fact_loans | 0 | fail | pass |
