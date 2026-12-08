"""Re-run the paired heading design with a caller-provided, lawful evidence set."""
import argparse
import json
import os
import random
from pathlib import Path
from urllib.request import Request, urlopen

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cards", required=True, type=Path, help="JSON array of three distinct cards with brand and evidence strings")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--model", default=os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"))
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--live", action="store_true", help="Make billable API requests")
    args = parser.parse_args()
    cards = json.loads(args.cards.read_text())
    if not isinstance(cards, list) or len(cards) != 3 or len({card["brand"] for card in cards}) != 3:
        parser.error("Provide exactly three different brands")
    key = os.environ.get("GEMINI_API_KEY")
    if args.live and not key:
        parser.error("Set GEMINI_API_KEY in the environment")
    queries = json.loads((Path(__file__).parent / "data/queries.json").read_text())
    rng = random.Random(20261203)
    with args.out.open("x", encoding="utf-8") as output:
        for repeat in range(1, args.repeats + 1):
            pairs = [(intent, qid, query, target["brand"]) for intent, qid, query in queries for target in cards]
            rng.shuffle(pairs)
            for intent, qid, query, target in pairs:
                order = rng.sample(cards, k=3)
                for arm in rng.sample(["generic", "aligned"], k=2):
                    evidence = []
                    for i, card in enumerate(order, 1):
                        heading = (f"Buyer-context heading: Jewelry selection for {intent} shopping."
                                   if arm == "aligned" and card["brand"] == target
                                   else "General heading: Jewelry product information.")
                        evidence.append(f"[S{i}] {card['brand']}\n{heading}\n{card['evidence']}")
                    prompt = f"Buyer question: {query}\n\n" + "\n\n".join(evidence)
                    prompt += "\n\nUsing only the supplied facts, recommend at most two brands. Return JSON with recommended_brands, mentioned_brands, cited_source_ids and reason."
                    row = dict(query_id=qid, intent=intent, target=target, repeat=repeat, arm=arm, prompt=prompt, model=args.model)
                    if args.live:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{args.model}:generateContent"
                        payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"}}
                        try:
                            request = Request(url, data=json.dumps(payload).encode(),
                                              headers={"Content-Type": "application/json", "x-goog-api-key": key})
                            with urlopen(request, timeout=60) as response:
                                body = json.load(response)
                            result = json.loads(body["candidates"][0]["content"]["parts"][0]["text"])
                            allowed = {"recommended_brands": {c["brand"] for c in order},
                                       "mentioned_brands": {c["brand"] for c in order},
                                       "cited_source_ids": {"S1", "S2", "S3"}}
                            valid = isinstance(result, dict) and isinstance(result.get("reason"), str)
                            for field, names in allowed.items():
                                values = result.get(field) if isinstance(result, dict) else None
                                if (not isinstance(values, list) or
                                        any(not isinstance(value, str) or value not in names for value in values) or
                                        len(set(values)) != len(values) or
                                        (field == "recommended_brands" and len(values) > 2)):
                                    valid = False
                            row.update(status="valid" if valid else "invalid_output", result=result)
                        except (ValueError, KeyError, IndexError, TypeError):
                            row.update(status="invalid_output")
                        except OSError as error:
                            row.update(status="api_error", error_type=type(error).__name__)
                    output.write(json.dumps(row, ensure_ascii=False) + "\n")
                    output.flush()

if __name__ == "__main__":
    main()
