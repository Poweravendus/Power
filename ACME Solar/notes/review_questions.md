# ACME Project List – review questions (running log)

One combined question per issue, with the rows it covers. Added as we go row by row.
The Excel is not changed; fixes are decided later.

## Q1. Debt where no figure is disclosed

Where the company gives no debt figure, are we assuming debt = 75% of project cost (Key Sheet C107)?

- Rows: 40 Surya, 41 Sun, 42 Renewtech, 43 Platinum, 46 Sigma NHPC, 47 Sigma Tata, 48 Urja One SECI, 52 Renewtech Fifth, 53 Marigold REMCL, 54 Greentech Twenty, 58 Alpha, 59 Omega, 60 Marigold NTPC, 61 Greentech Sixteen, 79–80 Greentech Ninth / Tenth.
- Things to weigh: where ACME does disclose debt, it is 84–108% of Project Data capex:
  - 44 Venus 95%;
  - 45 Hybrid Urja 108% (derived figure);
  - 49 Urja One NHPC 99%;
  - 50 Greentech Seventh 94%;
  - 51 Renewtech Sixth 84%.

## Q2. Which project cost is used

The Key Sheet has two capex figures for every project:
- col T = MW × generic type rate (Key Sheet C101–C105);
- col AI = MW × Project Data rate.

Debt (col U) and equity (col V) are calculated on col T. Which cost should the model use, and should debt and equity be based on it?

- Rows: all UC and pipeline projects, 40–61.
- Biggest gaps (T vs AI, Rs mn):
  - 50 Greentech Seventh 45,000 vs 28,125;
  - 43 Platinum 35,000 vs 21,875;
  - 51 Renewtech Sixth and 54 Greentech Twenty 33,000 vs 18,750 each;
  - 53 Marigold REMCL 14,300 vs 30,550, the opposite direction.
- Row 40: 27,500 vs 25,625.

## Row status

| Row | Project | Feedback kept | Dropped from the earlier notes |
|---|---|---|---|
| 40 | Acme Surya Power | Q1 (debt 75%) only | Config text (wind, Fatehgarh-I), state text, two capex figures (T vs AI) |
