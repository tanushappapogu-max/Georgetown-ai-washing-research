# Tokenizer report

Corpus: `sp493/analysis_full/sentences.csv.gz` (sha256 8458bb687e1ede66...), 5,407,402 sentences read.
Vocabulary: 16,000 tokens (5 special, 20 protected forms, 101 base characters incl. the word marker, 15,874 merges).
Settings: {"vocab_size_requested": 16000, "min_char_count": 100, "min_word_count": 2, "min_pair_count": 2, "distinct_pretokens": 165828, "pretokens_used_for_merges": 102120, "unicode_version": "16.0.0", "corpus_rows": 5407402, "corpus_sha256": "8458bb687e1ede66a74d1965b64b57f32722990268a92ae9a0108f17211b0607", "corpus": "sp493/analysis_full/sentences.csv.gz"}.
Time: counting 71s, training 6s.

## Lengths and unknowns
Measured on 324,446 sample sentences (rows whose index mod 50 is 0, 1 or 2; they were part of training, which is fine for a tokenizer because it uses no labels).

| measure | value |
|---|---|
| tokens per sentence: mean / median / 95th / 99th / max | 21.1 / 18 / 49 / 68 / 1337 |
| tokens per window (prev + target + next + 3 specials): median / 95th / 99th | 64 / 120 / 153 |
| windows longer than 128 tokens | 3.32% |
| windows longer than 256 tokens | 0.02% |
| [UNK] share of tokens | 0.0018% |
| sentences with any [UNK] | 109 (0.034%) |

## How terms are split

| text | tokens |
|---|---|
| AI | ▁AI |
| AI-powered | ▁AI · - · powered |
| non-AI | ▁non · - · AI |
| artificial intelligence | ▁artificial · ▁intelligence |
| machine learning | ▁machine · ▁learning |
| generative AI | ▁generative · ▁AI |
| agentic | ▁agentic |
| large language models | ▁large · ▁language · ▁models |
| Copilot | ▁Cop · ilot |
| Gemini | ▁G · em · ini |
| Agentforce | ▁Agentforce |
| hyperscaler | ▁hyperscaler |
| hyperscalers | ▁hyperscalers |
| inference | ▁inference |
| Trainium | ▁Train · ium |
| Blackwell | ▁Black · well |
| NotebookLM | ▁Note · book · L · M |
| CHAIR | ▁CH · A · IR |
| HPAI | ▁HP · A · I |
| EBITDA | ▁EBITDA |
| year-over-year | ▁year-over-year |
| basis points | ▁basis · ▁points |
| $4.2 billion | ▁$ · 4 · . · 2 · ▁billion |
| grew 4.2 | ▁grew · ▁ · 4 · . · 2 |
| 23% | ▁ · 2 · 3 · % |

## Text outside the character range
Sentences with characters at or above U+2100 after normalization (become [UNK]): 698. Top firms: AFL 222, CVS 119, CAH 74, KHC 35, HIG 34, GL 32, CMS 26, BALL 14, IBKR 11, DOW 10.
Of those, sentences with U+FFFD replacement characters not between spaces (broken encoding): 331. Top firms: CAH 74, KHC 35, HIG 34, GL 32, CMS 26, BALL 14, DOW 10, GRMN 10, KO 10, HLT 9.
Rare characters below that range (fewer than --min-char-count uses) also become [UNK]; they are included in the [UNK] rows of the table above.
