#!/usr/bin/env python3
"""B8: the best-response underline marks ONE player's number, at any draw dpi.

WHY THIS GATE EXISTS
--------------------
Until 2026-11-18 ``draw_payoff_matrix(highlight="best_response")`` drew ONE line under the whole payoff pair whenever
EITHER player was best-responding in a cell, while its docstring promised "each player's weak best-response payoff".
Worksheet 2.1 asks students to find "a cell marked by **both**" players, which that figure could not show; the L2 red
team (2026-11-17, four reviewers) found it. Each mark is now a ``_PayoffUnderline`` placed at draw time under the ink
of its own number.

WHAT THIS GATE CHECKS
---------------------
* Each underline lies under its own number's INK, measured independently of the engine from the RENDERED PIXELS:
  the text is drawn alone, its ink columns are read from the canvas, split at the widest gap (the comma and space),
  and each segment must sit inside its number's half, with at least half of that number's ink above it.
* The marks are per player: in the Prisoner's Dilemma the row player marks (C, NC) and (C, C), the column player
  (NC, C) and (C, C), so (C, C) carries two segments and the two do not overlap.
* The placement is the same, as a fraction of the text's width, at 100, 200 and 1.37 x 200 dpi (retina is 2x).
* Every other highlight draws no underline.

WHAT THIS GATE CANNOT SEE
-------------------------
* Colour, thickness and whether the reader notices the mark: it measures position only.
* Fonts other than the one this machine resolves; the container's DejaVu is checked by rendering there.

RED CASE: ``_red_case_full_width_fails`` builds the OLD geometry (one segment across the pair) and confirms the
under-its-own-number predicate rejects it.

    python3 tests/test_payoff_underline.py
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from cs470_engine import plot_style as ps  # noqa: E402

PD = [[(-1, -1), (-10, 0)], [(0, -10), (-4, -4)]]


def _number_ink_halves(text_artist, fig):
    """Ink columns of ``text_artist`` drawn alone, split into (first number, second number) pixel ranges."""
    others = [a for a in fig.findobj() if a is not text_artist and hasattr(a, "set_visible")
              and a is not fig and a is not fig.patch]
    vis = {a: a.get_visible() for a in others}
    for a in others:
        a.set_visible(False)
    for ax in fig.axes:
        ax.set_visible(True)
        ax.patch.set_visible(False)
    text_artist.set_visible(True)
    fig.canvas.draw()
    img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].mean(axis=2)
    for a, v in vis.items():
        a.set_visible(v)
    bb = text_artist.get_window_extent(fig.canvas.get_renderer())
    h = img.shape[0]
    rows = slice(int(h - bb.y1), int(h - bb.y0) + 1)
    cols = np.where((img[rows, :] < 200).any(axis=0))[0]
    cols = cols[(cols >= bb.x0 - 1) & (cols <= bb.x1 + 1)]
    gaps = np.diff(cols)
    # the pair is "(a, b)": the widest gap inside the ink is the space after the comma
    k = int(np.argmax(gaps))
    first = (cols[0], cols[k])          # "(a,"
    second = (cols[k + 1], cols[-1])    # "b)"
    return first, second


def _under_own_number(seg, own, other):
    """A segment (x0, x1) lies under its own ink range and not under the other number's."""
    x0, x1 = seg
    overlap_own = max(0.0, min(x1, own[1]) - max(x0, own[0]))
    overlap_other = max(0.0, min(x1, other[1]) - max(x0, other[0]))
    return overlap_own >= 0.5 * (x1 - x0) and overlap_other <= 0.5


def _draw(dpi, highlight="best_response"):
    fig, ax = plt.subplots(figsize=(4, 4), dpi=dpi)
    ps.draw_payoff_matrix(ax, PD, row_strategies=["NC", "C"], col_strategies=["NC", "C"], highlight=highlight)
    fig.canvas.draw()
    return fig, ax


def test_marks_are_per_player():
    fig, ax = _draw(100)
    marks = {}
    for u in ax.get_children():
        if isinstance(u, ps._PayoffUnderline):
            marks.setdefault(u._pair_text.get_text(), []).append(u.part)
    plt.close(fig)
    # row player best-responds at (C, NC) "(0, -10)" and (C, C); column player at (NC, C) "(-10, 0)" and (C, C)
    assert sorted(marks.get(ps._format_pair(0, -10), [])) == [0], marks
    assert sorted(marks.get(ps._format_pair(-10, 0), [])) == [1], marks
    assert sorted(marks.get(ps._format_pair(-4, -4), [])) == [0, 1], marks
    assert ps._format_pair(-1, -1) not in marks, marks


def test_each_mark_under_its_own_number():
    for dpi in (100, 200, 274):
        fig, ax = _draw(dpi)
        r = fig.canvas.get_renderer()
        unders = [u for u in ax.get_children() if isinstance(u, ps._PayoffUnderline)]
        spans = {id(u): u.span_px(r)[:2] for u in unders}
        for u in unders:
            first, second = _number_ink_halves(u._pair_text, fig)
            own, other = (first, second) if u.part == 0 else (second, first)
            assert _under_own_number(spans[id(u)], own, other), (dpi, u._pair_text.get_text(), u.part,
                                                                 spans[id(u)], first, second)
        plt.close(fig)


def test_dpi_invariant_fraction():
    fracs = {}
    for dpi in (100, 200, 274):
        fig, ax = _draw(dpi)
        r = fig.canvas.get_renderer()
        for u in ax.get_children():
            if isinstance(u, ps._PayoffUnderline):
                x0, x1, _ = u.span_px(r)
                bb = u._pair_text.get_window_extent(r)
                fracs.setdefault((u._pair_text.get_text(), u.part), []).append(
                    ((x0 - bb.x0) / bb.width, (x1 - bb.x0) / bb.width))
        plt.close(fig)
    for key, vals in fracs.items():
        lo = [v[0] for v in vals]
        hi = [v[1] for v in vals]
        assert max(lo) - min(lo) < 0.03 and max(hi) - min(hi) < 0.03, (key, vals)


def test_other_highlights_draw_no_underline():
    for h in ("none", "nash", "deletion"):
        fig, ax = _draw(100, highlight=h)
        assert not any(isinstance(a, ps._PayoffUnderline) for a in ax.get_children()), h
        plt.close(fig)


def _red_case_full_width_fails():
    """The OLD geometry, one segment across the whole pair, must fail the own-number predicate."""
    fig, ax = _draw(100)
    r = fig.canvas.get_renderer()
    u = next(u for u in ax.get_children() if isinstance(u, ps._PayoffUnderline) and u.part == 0)
    bb = u._pair_text.get_window_extent(r)
    first, second = _number_ink_halves(u._pair_text, fig)
    plt.close(fig)
    full = (bb.x0 + 0.05 * bb.width, bb.x1 - 0.05 * bb.width)
    return not _under_own_number(full, first, second)


def main():
    tests = [test_marks_are_per_player, test_each_mark_under_its_own_number, test_dpi_invariant_fraction,
             test_other_highlights_draw_no_underline]
    bad = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except AssertionError as e:
            bad += 1
            print(f"FAIL {t.__name__}: {e}")
    if _red_case_full_width_fails():
        print("PASS red case: a full-width segment is rejected")
    else:
        bad += 1
        print("FAIL red case: a full-width segment passed the predicate; the gate cannot fail")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
