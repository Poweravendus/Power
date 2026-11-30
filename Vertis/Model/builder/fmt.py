"""Formatting pass in the New Energy Infra Trust template style.
Every row inside a section is filled: label column + historical columns dark grey (D9D9D9), forecast columns light grey
(F2F2F2); the only unfilled (white) rows are the gaps where a new section starts."""
from copy import copy
from openpyxl.styles import PatternFill, Border, Side, Font
from openpyxl.utils import get_column_letter as L
from vstyle import GREY_LAB, GREY_DAT, KEY_FILL

BLACK_SIDE = Side(style='thin', color='FF000000')
BLUEISH = ('FF0000FF', 'FF008000')


def _fill_row(ws, r, dark_cols, light_cols, hist_black=True):
    for c in dark_cols:
        cell = ws.cell(r, c)
        cell.fill = GREY_LAB
        if hist_black and cell.font is not None and cell.font.color is not None and cell.font.color.rgb in BLUEISH:
            f = copy(cell.font); f.color = 'FF000000'; cell.font = f
    for c in light_cols:
        ws.cell(r, c).fill = GREY_DAT


def _box(ws, r, cols):
    for c in cols:
        ws.cell(r, c).border = Border(top=BLACK_SIDE, bottom=BLACK_SIDE)


def _check_style(ws, r, cols):
    for c in cols:
        cell = ws.cell(r, c)
        f = copy(cell.font); f.color = 'FFFF0000'; f.bold = True; cell.font = f


def clear_fills(ws, max_col):
    none = PatternFill(fill_type=None)
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=2, max_col=max_col):
        for cell in row:
            cell.fill = none
            cell.border = Border()


def format_consolidated(ws, R, T0, n_hist_cols, last_col, main=True):
    """n_hist_cols: number of actual columns starting at C (FY24, FY25, FY26, H1FY27A)."""
    clear_fills(ws, last_col)
    dark = [2] + list(range(3, 3 + n_hist_cols))
    light = list(range(3 + n_hist_cols, last_col + 1))
    AS = R['as_hdr']
    sections = [(R['title'], R['ndcf_ok'], R['hdr']), (R['bs_hdr'], R['bsdiff'], R['bs_hdr']), (R['cf_hdr'], R['cf_chk'], R['cf_hdr']),
                (R['wc_hdr'], R['pay_d'], R['wc_hdr']), (R['nd_hdr'], R['ndcf'], R['nd_hdr']), (R['di_hdr'], R['di_post'], R['di_hdr']),
                (R['aum_hdr'], R['ndaum'], R['aum_hdr'])] + ([(AS + 17, T0 + 3, AS + 17)] if main else [])
    for a, b, hdr in sections:
        for r in range(a, b + 1):
            _fill_row(ws, r, dark, light)
        _box(ws, hdr, range(2, last_col + 1))
    if not main:
        for k in ('bsdiff', 'cf_chk'):
            _check_style(ws, R[k], range(3, last_col + 1))
        return
    # assumptions block: label dark, value light (as template)
    for r in range(AS, AS + 16):
        _fill_row(ws, r, [2], [3])
    _box(ws, AS, [2, 3])
    for k in ('bsdiff', 'cf_chk'):
        _check_style(ws, R[k], range(3, last_col + 1))
    for k in ('pat', 'pat_u', 'ebitda', 'pbt', 'ndcf', 'di_act', 'nav'):
        pass


def format_assets(ws, info, START, BLOCK, R, sum_first, sum_total):
    last = 3 + 17   # C..T
    clear_fills(ws, 12 if False else last)
    light = list(range(3, last + 1))
    for r in range(5, 10):
        _fill_row(ws, r, [2], light)
    _box(ws, 5, range(2, last + 1))
    for x in info:
        r0 = START + x['i'] * BLOCK
        for r in range(r0, r0 + R['drhp'] + 1):
            _fill_row(ws, r, [2], light)
        _box(ws, r0, range(2, last + 1))
        for k in ('ev', 'ev_attr'):
            for c in (2, 3):
                ws.cell(r0 + R[k], c).fill = KEY_FILL
    s0 = sum_first - 1
    for r in range(s0, sum_total + 3):
        _fill_row(ws, r, [2], list(range(3, 11)))
    _box(ws, s0, range(2, 11))
    for r, cols in ((sum_total + 1, [10]), (sum_total + 2, [5])):
        _check_style(ws, r, cols)
    for r in (sum_total,):
        for c in (2, 3, 4, 6, 9):
            ws.cell(r, c).fill = KEY_FILL


def format_irr(ws, tops, last_col):
    clear_fills(ws, last_col)
    light = list(range(3, last_col + 1))
    for a, b in ((4, 6), (8, 11)):
        for r in range(a, b + 1):
            _fill_row(ws, r, [2], light if a == 4 else list(range(3, 3 + 18)), hist_black=False)
    _box(ws, 8, range(2, 3 + 18))
    for t in tops:
        for r in range(t, t + 8):
            _fill_row(ws, r, [2], light, hist_black=False)
        _box(ws, t, range(2, last_col + 1))
        for c in (2, 3):
            ws.cell(t + 7, c).fill = KEY_FILL
