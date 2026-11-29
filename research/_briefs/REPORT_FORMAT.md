# Company report: outline and format (the investor's standard, set 29-Nov-2026)

## The rule
- **Simple.** Company heading, then a sub-heading per section, then pointers (bullets).
- **No decorative lines or rules under headings.** It must not look machine-built.
- **Follow the investor's own report format:** his PGInvIT initiating-coverage note. Its styles and page setup are saved as `report_template.docx` in this folder (body empty).
- **Build every report on `report_template.docx`.**
- Not every section applies to every company. This is the broad plan; drop or merge what doesn't fit.

## Outline (in this order)
1. Company overview
2. Business model
3. Industry
4. Explain products
5. Segments and segmental analysis
6. Historical numbers and commentary
7. Value chain
8. Moat (sources, limits, evidence in the numbers, verdict; added 29-Nov-2026 at the investor's request)
9. Growth drivers: across the industry, and company-specific
10. Our assumptions and future numbers
11. Peer comparison
12. Our outlook (investment thesis), valuation and target price
13. Risks

## Format (taken from the PGInvIT note)
**Page and fonts**
- A4. Margins: left 2.0 cm, others 2.54 cm.
- Double-line page border, as in the template.
- Page number bottom right. No header text.
- Calibri throughout. Body 10pt, justified.

**Title and key-information table**
- Title: the company name, bold, 12pt.
- Then the key-information table (6 columns):
  - row 1: Name | company (merged) | Date | dd-Mon-yy
  - row 2: Sector | ... (merged) | Author | Dheeraj Kripalani
  - row 3: Current Market Price (Rs) | value | Market Cap (Rs Crore) | value | Rating | value
  - row 4: Target Price (Rs) | value | Basis | e.g. 20x FY29E EPS | Upside | %
  - row 5: "Reason for Report: Initiating Coverage", merged across the full width
- Label cells: bold, grey fill (D9D9D9), as in the PGInvIT note.

**Headings and bullets**
- Section heading: Calibri 11pt bold, colour 0F4761. No underline, no rule.
- Sub-heading: Calibri 10pt bold, black.
- Table caption: Calibri 10pt bold, underlined.
- Pointers use the List Bullet style:
  - square bullet: numId 9, level 0;
  - tick bullet: numId 20, level 0 (used for the investment thesis points).
  - Each pointer starts with a **bold lead phrase**, then plain text.

**Tables**
- Table Grid, fixed widths, rows that do not split across pages.
- Header row: light-blue fill (DDEBF7), bold, centred.
- Numbers right-aligned. Total and key rows bold with a grey fill (F2F2F2). Font 9pt.

**Text conventions**
- Source and footnote lines: 8pt italic grey (595959).
- Add a share-price chart where it helps (e.g. since listing).
- Rs. and Rs. crore, never the rupee symbol. No em-dashes.

Reference build: `Qualiance_International/scripts/build_note_v5.py` (helpers `heading`, `sub`, `caption`, `bullet`, `table`, `note` and the key-information table). Copy it for each new company.

## Content rules
- Every number comes from the agreed model (the latest single-case model, `<TICKER>_Model_v3.xlsx` or newer).
- Plain language. Red flags carry a document and page.
- Length: as short as the content allows. Use pointers, not paragraphs.
