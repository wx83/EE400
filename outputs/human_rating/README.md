# Human topic rating (Milestone 4)

Open `rating_sheet.csv` (Excel or Google Sheets). **Do not open `rating_key_DO_NOT_OPEN.csv`** until you have finished: it says which model and K each item came from, and the sheet is blind so that knowing K cannot bias your rating.

- Block A (A01–A26): LDA topics, mixed from three candidate numbers of topics.
- Block B (B01–B40): K-means clusters, mixed from two candidate numbers of clusters.

For each row, read the 10 top terms and the two example episode titles, then fill in:

| Code | Meaning |
|---|---|
| **C** | Coherent subject: you could name it in a few words (for example "2012 campaign") |
| **F** | Format: introductions, sign-offs, call-in turns, a named recurring segment |
| **G** | Generic talk: no clear subject (people, lot, say, things …) |
| **M** | Mixed: two or more unrelated subjects |

`short_label` is optional: a 2–5 word name for C items.

Rate quickly (about 20 seconds per row, ~25 minutes in total). When you are done, save the file under the same name and tell Claude; the share of C ratings per K is then computed from the key and goes into the "human assessment" boxes on the LDA and LSA + K-means slides.
