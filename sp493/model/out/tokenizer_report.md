# Tokenizer report

Corpus: `sp493/analysis_full/sentences.csv.gz`, 5,415,775 sentences read.
Vocabulary: 16,000 tokens (5 special, 20 protected forms, 103 base characters incl. the word marker, 15,873 merges).
Settings: {"vocab_size_requested": 16000, "min_char_count": 100, "min_word_count": 2, "min_pair_count": 2, "distinct_pretokens": 166007, "pretokens_used_for_merges": 102272, "corpus_rows": 5415775, "corpus": "sp493/analysis_full/sentences.csv.gz"}.
Time: counting 43s, training 3s.

## Lengths and unknowns
Measured on 324,948 sample sentences (rows whose index mod 50 is 0, 1 or 2; they were part of training, which is fine for a tokenizer because it uses no labels).

| measure | value |
|---|---|
| tokens per sentence: mean / median / 95th / 99th / max | 21.1 / 18 / 48 / 68 / 1069 |
| tokens per window (prev + target + next + 3 specials): median / 95th / 99th | 63 / 119 / 155 |
| windows longer than 128 tokens | 3.18% |
| windows longer than 256 tokens | 0.16% |
| [UNK] share of tokens | 0.0090% |
| sentences with any [UNK] | 509 (0.157%) |

## How terms are split

| text | tokens |
|---|---|
| AI | ▁AI |
| AI-powered | ▁AI · - · powered |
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
| NotebookLM | ▁Not · eb · ook · L · M |
| EBITDA | ▁EBITDA |
| year-over-year | ▁year-over-year |
| basis points | ▁basis · ▁points |
| $4.2 billion | ▁$ · 4 · . · 2 · ▁billion |
| 23% | ▁2 · 3 · % |

## Text outside the character range
Sentences with characters at or above U+2100 after normalization (become [UNK]): 7,410. Top firms: DTE 581, DE 515, DECK 512, GPN 506, CBRE 482, MAS 481, DAL 371, KHC 338, ABNB 320, BA 298.
Sentences with U+FFFD replacement characters (broken encoding): 6,975. Top firms: DTE 581, DE 514, DECK 512, GPN 506, CBRE 482, MAS 481, DAL 371, KHC 338, ABNB 320, BA 298.
