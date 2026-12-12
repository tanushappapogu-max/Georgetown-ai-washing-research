"""weak_labels.time_votes: the rule labels the v2 model's time head is trained on. The sentences were written for these
tests, with invented names and numbers; a few stock phrases ("Thank you.", the usual call boilerplate) also occur in
real calls."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sp493" / "model"))
import weak_labels as WL  # noqa: E402


class TimeRules(unittest.TestCase):
    def check(self, want, sentences):
        for s in sentences:
            with self.subTest(sentence=s):
                self.assertEqual(WL.time_votes(s), [want] if want else [])

    def test_future(self):
        self.check("future", [
            "We expect revenue to grow 12% next year.",
            "The acquisition will close in the second quarter.",
            "We plan to roll the assistant out to every store by 2027.",
            "Freight costs should come down once the new depot opens.",
            "We believe AI could transform how we underwrite.",
            "AI has the potential to reshape our cost base.",
            "We raised our full-year guidance.",
            "Our guidance assumes a stable macro environment.",
            "We are on track to deliver $2 billion of savings.",
            "How should we think about margins for next year?",
            "We are targeting 10% growth.",
            "We might be able to shorten onboarding with these tools.",
            "We project revenue of $5 billion for the year.",
            "The plant is set to open in the second half.",
            "Shipments are expected to reach 40,000 units by 2028.",
        ])

    def test_future_wins_over_past_and_over_what_the_speaker_announces(self):
        self.check("future", [
            "Revenue grew 12%, and we expect that to continue.",
            "I will say, though, the rollout will probably need two more quarters.",
            "The core business, if you will, will grow faster next year.",
            "As you'll see, margins will expand next year.",
            "My next question is, how do you expect margins to trend next year?",
            "We won't provide the same level of discounting next year.",
            "We'll go to market with a new product in the spring.",
        ])

    def test_past(self):
        self.check("past", [
            "Revenue grew 12% year over year.",
            "We launched our AI assistant last quarter and customers are loving it.",
            "We deployed our AI agents to 2,000 customers in the quarter.",
            "Store count passed 1,200 by the end of 2024, rising 6% year over year.",
            "The tool was chosen by a large retailer because it could be scaled across 28 sites.",
        ])

    def test_an_expectation_looked_back_on_is_past(self):
        self.check("past", [
            "Results came in better than we expected.",
            "We have anticipated that for some time.",
            "We were going to launch in March but pushed it out.",
            "Revenue came in above our guidance.",
            "Our third quarter bookings were comfortably ahead of our internal forecast.",
        ])

    def test_present(self):
        self.check("present", [
            "Thank you.",
            "AI is embedded in every product we sell.",
            "Our pipeline of AI products is deep.",
            "As you'd expect, we're watching input costs closely.",
            "Our legacy business, if you will, is growing more slowly.",
            "Most of that is due to our regional store mix.",
            "These figures do not include the many solar projects that are under review.",
            "Admittedly, some of these could be messy, and that is the hard part.",
            "We see the importance of precise targeting.",
        ])

    def test_the_call_itself_is_present(self):
        self.check("present", [
            "I'll now turn the call over to Maria.",
            "The CFO will begin with an overview of our results.",
            "Our first question will come from Dana Cho with Harbor Securities.",
            "We'll go to Dana Cho with Harbor Securities.",
            "We will take our last question from Sam Lee at Northfield Capital.",
            "We'll take one more question.",
            "We'll now open the call for questions.",
            "Parts of today's discussion will contain forward-looking statements about our plans.",
            "These statements are subject to risks and uncertainties.",
            "In addition, we will refer to non-GAAP measures during today's discussion.",
            "A replay of this call will be available on our website.",
            "As a reminder, this call may be recorded.",
            "Once you are placed in the queue, a tone will sound.",
            "We look forward to speaking with you next quarter.",
            "I won't get into the timing of each launch here.",
            "We're not going to give specific guidance on that today.",
            "I was going to say the same thing.",
        ])

    def test_no_cue_is_no_label(self):
        self.check(None, ["Wind paired with batteries and new transmission lines."])


if __name__ == "__main__":
    unittest.main()
