import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sp493" / "analysis_full"))
import run_measure as rm  # noqa: E402

# Shapes seen in the 396 FactSet official transcripts (2026-11-10 survey), with pdftotext's wide spacing.
FURNITURE = [
    "                                  Copyright � 2001-2022 FactSet CallStreet, LLC",
    "Copyright © 2001-2023 FactSet CallStreet, LLC",
    "DTE Energy Co. (DTE)              Corrected Transcript",
    "Norfolk Southern Corp. (Nsc) I Corrected Transcript",
    "Q4 2021 Earnings Call                            10-Feb-2022",
    "IDEXX Laboratories, Inc. IDXX Q4 2021 Earnings Call Feb. 3, 2022",
    "www.CallStreet.com • 212-849-4070 • Copyright © 2009 CallStreet 3",
    "FACTSET: callstreet 12",
]
SPEECH = [
    "Now turning to our Q1 results, our business performed well.",
    "We license FactSet data for our analytics products.",
    "Copyright protection matters a great deal to our content business.",
    "Welcome to the Q4 2021 earnings call for DTE Energy.",
    "The Q4 2021 Earnings Call is being recorded on 10-Feb-2022 and will be replayed.",
    "Revenue from Corrected Transcript Services (CTS) grew in the quarter.",
]


class FactSetPageLines(unittest.TestCase):
    def test_furniture_is_dropped(self):
        for line in FURNITURE:
            self.assertTrue(rm.factset_page_line(line), line)

    def test_speech_is_kept(self):
        for line in SPEECH:
            self.assertFalse(rm.factset_page_line(line), line)

    def test_cleanup_drops_page_lines_after_the_first_section(self):
        body = ["1-877-FACTSET www.callstreet.com 2", "", "MANAGEMENT DISCUSSION SECTION",
                "Operator: Welcome to the call.", "Copyright � 2001-2022 FactSet CallStreet, LLC",
                "DTE Energy Co. (DTE)   Corrected Transcript", "", "Q4 2021 Earnings Call      10-Feb-2022",
                "We grew this quarter."]
        kept, n = rm.drop_factset_page_lines(body)
        self.assertEqual(n, 3)
        self.assertEqual(kept, ["1-877-FACTSET www.callstreet.com 2", "", "MANAGEMENT DISCUSSION SECTION",
                                "Operator: Welcome to the call.", "", "We grew this quarter."])

    def test_generic_reader_drops_headers_with_varying_spacing(self):
        body = "\n".join([
            "PRESENTATION", "",
            "We grew revenue by 5% this quarter and expect more next year.",
            "CMS Energy Corp. (CMS)        Corrected Transcript",
            "Our capital plan remains on track for the full year.", "",
            "CMS Energy Corp. (CMS)                    Corrected Transcript", "",
        ])
        turns, _, _ = rm.generic_turns(body)
        text = " ".join(t.text for t in turns)
        self.assertNotIn("Corrected Transcript", text)
        self.assertIn("capital plan", text)


# --- Whole-call regressions from the 2026-11-10 audit of the first FactSet fix; each failed on that version ---
DOTS = "." * 150
META = "# X - 2021_Q3 Earnings Call (transcript)\n\n- **Ticker:** X\n\n---\n"


def run(body_lines, folder="x"):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "t.md"
        p.write_text(META + "\n".join(body_lines) + "\n", encoding="utf-8")
        m, units = rm.measure(p, folder)
    return m, " ".join(u["text"] for u in units)


def cover(company="Ameren Corp. (AEE)"):
    return ["Corrected Transcript", "04-Nov-2021", company, "Q3 2021 Earnings Call",
            "1-877-FACTSET www.callstreet.com", "Copyright © 2001-2021 FactSet CallStreet, LLC", ""]


def plain_page(n, company="Ameren Corp. (AEE)"):          # pdftotext without -layout
    return ["", "1-877-FACTSET www.callstreet.com", "", str(n), "Copyright © 2001-2021 FactSet CallStreet, LLC",
            "", company, "Q3 2021 Earnings Call", "", "Corrected Transcript", "04-Nov-2021", ""]


class FactSetFixRegressions(unittest.TestCase):
    def test_company_line_alone_is_dropped(self):
        body = cover() + ["MANAGEMENT DISCUSSION SECTION", "Operator: Welcome to the call.", DOTS, "Jane Doe",
                          "Chief Executive Officer, Ameren Corp.", "Such statements include those about future"] \
            + plain_page(2) + ["expectations and plans. Revenue grew in the"] + plain_page(3) \
            + ["quarter as we expected."] + plain_page(4) + ["We remain on track."]
        m, text = run(body, "aee")
        self.assertEqual(m["parser"], "filter:factset")
        self.assertIn("future expectations and plans.", text)
        self.assertNotIn("(AEE)", text)

    def test_dropping_page_lines_never_hands_a_title_slot_to_speech(self):
        # IEX_2025_Q4 lines 508-519: a repeat speaker has no title line; the page header used to fill that slot
        body = cover("IDEX Corp. (IEX)") + [
            "QUESTION AND ANSWER SECTION", "Operator: Our next question comes from Vladimir Bystricky.", DOTS,
            "Vladimir Bystricky                                         Q", "",
            "1-877-FACTSET www.callstreet.com                                9", "",
            "                     Copyright © 2001-2026 FactSet CallStreet, LLC",
            "IDEX Corp. (IEX)                                      Corrected Transcript", "",
            "Q4 2025 Earnings Call                                                04-Feb-2026", "",
            "Okay. So, roughly flattish volumes overall across the portfolio with positive volumes in HST and some",
            "negative in FSDP and FMT. Is it the right way to think about it?", DOTS, "Sean M. Gillen   A", "",
            "Analyst-turned-CFO, IDEX Corp.", "That's exactly right."]
        m, text = run(body, "iex")
        self.assertIn("roughly flattish volumes", text)
        self.assertNotIn("Corrected Transcript", text)

    def test_cleanup_applies_when_the_only_callstreet_is_a_dropped_footer(self):
        # IDXX_2023_Q1: every "callstreet" in the first 400 lines is a footer that FACTSET_PAGE drops
        hdr = "IDEXX Laboratories, Inc. IDXX                      Q1 2023 Earnings Call    May 2, 2023"
        body = ["QUESTION AND ANSWER SECTION", "Operator: Our first question comes from Jon Block.",
                "<Q – Jon Block – Stifel>: How did the quarter go, and what do you expect for the",
                "             www.CallStreet.com • 212-849-4070 • Copyright © 2001-2023 CallStreet 9", hdr,
                "rest of the year?", "<A – Jay Mazelsky – IDEXX>: It went well and we expect more growth."]
        m, text = run(body, "idxx")
        self.assertEqual(m["parser"], "filter:factset")
        self.assertIn("what do you expect for the rest of the year?", text)
        self.assertNotIn("CallStreet", text)

    def test_merged_disclaimer_is_cut(self):
        body = cover() + ["MANAGEMENT DISCUSSION SECTION", "Operator: Welcome to the call. We grew 5%.",
                          "Disclaimer The information herein is based on sources we believe to be reliable.",
                          "THE INFORMATION PROVIDED TO YOU HEREUNDER IS PROVIDED \"AS IS\"."]
        m, text = run(body, "aee")
        self.assertIn("We grew 5%.", text)
        self.assertNotIn("information herein", text)


class GenericFurnitureRegressions(unittest.TestCase):
    def test_refinitiv_and_sp_footers_are_dropped(self):
        body = "\n".join([
            "PRESENTATION", "", "We grew revenue by 5% this quarter and we expect",
            "©2023 Refinitiv. All rights reserved. Republication or redistribution of Refinitiv content, "
            "including by framing or similar means, is", "prohibited without the prior written consent of Refinitiv. "
            "'Refinitiv' and the Refinitiv logo are registered trademarks of Refinitiv and its",
            "affiliated companies.                    2",
            "more growth next year.", "spglobal.com/marketintelligence                         7",
            "Our capital plan remains on track."])
        turns, _, _ = rm.generic_turns(body)
        text = " ".join(t.text for t in turns)
        self.assertIn("we expect more growth next year.", text)
        for s in ("Refinitiv", "affiliated companies", "spglobal"):
            self.assertNotIn(s, text)

    def test_running_header_with_varying_spacing_is_dropped(self):
        body = "\n".join(["PRESENTATION", "", "We grew revenue by 5% this quarter and we expect",
                          "HP, Inc. (HPQ)      25-May-2022", "more growth next year. Margins improved",
                          "HP, Inc. (HPQ)                    25-May-2022", "again in the quarter. Cash flow was",
                          "HP, Inc. (HPQ)   25-May-2022", "strong."])
        turns, _, _ = rm.generic_turns(body)
        self.assertNotIn("HPQ", " ".join(t.text for t in turns))


if __name__ == "__main__":
    unittest.main()
