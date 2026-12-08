# AI Brand Recommendation Optimisation

An exploratory study by **Kaixin Wang** on which jewellery brands a shopping assistant recommends under controlled evidence exposure.

## Business problem

Brands need to know whether AI shopping answers recommend their products and which product information might make a difference. A brand can be visible in an answer without being recommended.

## Research questions

1. How do recommendation rates differ when the assistant receives evidence for the same three brands?
2. Does changing one product-card heading to reflect shopper intent change whether the model recommends the target brand?

## Methodology and data collection pipeline

A November pilot logged search candidates, extracted public product facts and audited source URLs, materials and prices before drafting comparable evidence cards. This pilot is separate from the December experiment. The historical collection scripts are earlier variants. The December collection notebook and the full December exports are the sources for the experiment reported here.

The December study supplies all three cards for every request. It records model outcomes separately as mentions, reported citations and recommendations. Validation checks brand names, source IDs, duplicates and the two-recommendation cap. Errors and malformed outputs are counted separately.

## Experimental design

Three target brands, nine shopping questions, two heading conditions and five repeats yield 270 requests. Questions cover gift, everyday and value shopping. Within each pair, the cards and their order are held constant and the target heading changes from generic to intent-aligned. The recorded model was Gemini 3.5 Flash-Lite, with temperature 0.7 and planning seed 20261203.

## Results and business implications

Of 270 requests, 241 returned valid answers, 24 had API errors and five returned invalid outputs. All 241 valid answers contributed one record per brand. Rates vary by shopping need, with Monica Vinader recommended in 68.2% of gift answers and 13.3% of value answers in this dataset.

![Recommendations by brand across 241 valid answers](results.svg)

Across 106 complete pairs, the target brand was recommended in **59 generic** and **63 aligned** answers (55.7% and 59.4%). Nine pairs improved, five worsened and 92 were unchanged. This descriptive difference makes heading alignment a reasonable candidate for further testing, alongside information completeness and relevance.

## Limitations

This is a small, single-model experiment with three brands and a constrained recommendation task. The supplied evidence included provisional product details and missing or uncertain prices, so value findings are exploratory. Findings are descriptive. A live shopping assistant’s retrieval pipeline and ranking may behave differently. Reported citations cannot establish actual evidence use. API errors and invalid responses reduce paired coverage.

## Reproduction instructions

- Python 3.10+. Install with `python3 -m pip install -r requirements.txt`.
- Run `python3 analyze.py` to recalculate the published descriptive results from the data in this repository. No API credentials or network access are needed.
- The released tables contain response counts, aggregated brand/intent indicators, and de-identified paired binary outcomes. They exclude raw prompts with historical product evidence, model outputs, third-party page text and source contact information.
- To build a new experiment with your own permitted evidence, supply a JSON array with three distinct objects of the form `{"brand":"Example","evidence":"Your product evidence"}`. Run `python3 replay.py --cards cards.json --out plan.jsonl` to generate a call plan without making requests. Add `--live` and set `GEMINI_API_KEY` in your environment to execute that plan. Live calls may incur charges. The public runner reproduces the paired design with your evidence. Historical generation is stochastic and the historical cards are excluded from this release.
- See `.env.example` for variable names. Export them in your shell. The scripts do not automatically load dotenv files.
