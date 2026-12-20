"""Read only public MTA feeds. Report new wording without publishing translations."""
import hashlib
import html
import json
import os
from pathlib import Path
import re
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent
TOKEN = re.compile(r"\[[A-Z0-9]+\]|(?:BxM?|SIM|QM?|BM?|M|X|T)\d+(?:-SBS|[A-Z])?|\d+")


def validate():
    data = (ROOT / "ka.json").read_bytes()
    doc = json.loads(data)
    if len(data) > 2_000_000 or doc["language"] != "ka" or type(doc["version"]) is not int or doc["version"] < 1:
        raise ValueError("Invalid dictionary metadata")
    if len(doc["categories"]) + len(doc["phrases"]) > 10000:
        raise ValueError("Dictionary too large")
    for key in ("categories", "phrases"):
        for source, target in doc[key].items():
            if (not source.strip() or len(source.encode()) > 8192 or len(target.encode()) > 16384
                    or not re.search("[ა-ჰ]", target) or "://" in target
                    or sorted(TOKEN.findall(source)) != sorted(TOKEN.findall(target))):
                raise ValueError("Invalid entry for " + repr(source))
    return doc


def messages(system):
    url = f"https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/camsys%2F{system}-alerts.json"
    with urllib.request.urlopen(url, timeout=30) as response:
        feed = json.load(response)
    for item in feed["entity"]:
        alert = item.get("alert", {})
        kind = alert.get("transit_realtime.mercury_alert", {}).get("alert_type")
        if kind:
            yield "categories", kind
        for key in ("header_text", "description_text"):
            for translation in (alert.get(key) or {}).get("translation", []):
                if translation.get("language") == "en" and translation.get("text", "").strip():
                    yield "phrases", translation["text"].strip()


def digest(text):
    return hashlib.sha256(text.strip().encode()).hexdigest()


def main():
    dictionary = validate()
    if "--validate" in sys.argv:
        return
    reviewed = set((ROOT / "reviewed.txt").read_text().splitlines())
    report = []
    for system in ("bus", "subway", "lirr", "mnr"):
        for group, text in sorted(set(messages(system))):
            if digest(text) in reviewed or text in dictionary[group]:
                continue
            if group == "phrases" and all(
                line.strip() in dictionary[group] or digest(line) in reviewed
                for line in text.splitlines() if line.strip()
            ):
                continue
            report.append(f"### {system} · {group}\n<pre>{html.escape(text)}</pre>\n\n{digest(text)}\n")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    output = f"## {len(report)} new messages to review\n" + "\n".join(report)
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(output[:900000 // 4])
    else:
        print(output)
    if report:
        sys.exit("New MTA wording. Review the run summary before updating ka.json.")


if __name__ == "__main__":
    main()
