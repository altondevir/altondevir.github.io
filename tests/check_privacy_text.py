#!/usr/bin/env python3
"""Check that the built Kumigen privacy page contains the policy text exactly.

Run after `python3 scripts/build.py` (or with --drafts for the preview build):

  python3 tests/check_privacy_text.py

It reads dist/privacy/kumigen/index.html, strips markup, and compares the
article text word for word with the policy text approved on INF-173.
"""
import html, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "dist" / "privacy" / "kumigen" / "index.html"

POLICY = """Kumigen Privacy Policy
Effective date: 2026-12-20
Kumigen is a Japanese-English bilingual reader app for Android, iPhone and iPad. It is operated by Nagaiware (legal name: Alejandro Lopez), based in Japan ("we", "us"). Contact: nagaiware@gmail.com.
1. What the app does
Kumigen opens EPUB and TXT books that you import, and translates them on your device with a translation model that you download. The original text is shown in the upper pane. The matching translation is shown in the lower pane when you tap a sentence.
2. Personal data we collect
None. The app has no account, no sign-in, no advertising and no analytics. We do not receive your books, translations, reading position, settings or usage data.
3. Data kept on your device
The app keeps the following data only on your device: imported books, their translations, your reading position, settings, your learning list, flashcard review results, and downloaded translation models and dictionaries. If you delete a book in the app, its stored text is removed. If you uninstall the app, Android removes the app's data from the device.
4. Network use
The app uses the internet only to download translation models and dictionaries that you select. These downloads are anonymous: they need no login and include none of your books or personal data. The download servers (for example Hugging Face) receive the usual technical request data of any download, such as your IP address, under their own privacy policies. After a download, reading and translation work offline. The app uses the Android internet and network-state permissions only for this purpose. It does not request access to your contacts, location, camera, microphone or accounts.
5. Your files
The app reads only the book files that you choose through the system file picker.
6. Backups
If Android backup or device transfer is on, Android can include app data such as books, translations and settings in your device backup. Downloaded models are excluded. You can turn backups off in your device settings.
7. Children
The app is a general reading tool. It is not directed to children. Because the app collects no personal data at all, we do not knowingly collect data from children.
8. Sharing and sale
We do not share or sell personal data, because we do not collect any.
9. Changes
If this policy changes, we publish the new version at this address with a new effective date.
10. Contact
For questions about this policy or the app, write to nagaiware@gmail.com."""

def norm(s):
    return re.sub(r"\s+", " ", s).strip()

def text_of(fragment):
    fragment = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S | re.I)
    # inline elements are removed without a space so "nagaiware@gmail.com" keeps its punctuation
    fragment = re.sub(r"</?(a|span|strong|em|time|b|i)\b[^>]*>", "", fragment, flags=re.I)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return norm(html.unescape(fragment))

def main():
    if not PAGE.is_file():
        sys.exit(f"missing {PAGE.relative_to(ROOT)}: run scripts/build.py first")
    doc = PAGE.read_text(encoding="utf-8")
    m = re.search(r'<article aria-labelledby="policy-title">(.*?)</article>', doc, re.S)
    if not m:
        sys.exit("FAIL: no <article> on the page")
    art = m.group(1)
    # drop the chrome around the policy body (eyebrow, heading, effective date) and read only the
    # policy prose: the intro paragraph plus the numbered sections
    intro = re.search(r'<p class="legal-intro">(.*?)</p>', art, re.S).group(1)
    sections = re.findall(r"<li>\s*(<h2>.*?</h2>)\s*(<p>.*?</p>)\s*</li>", art, re.S)
    got = text_of(" ".join([re.search(r"<h1[^>]*>(.*?)</h1>", art, re.S).group(1),
                           re.search(r'<p class="legal-date">(.*?)</p>', art, re.S).group(1),
                           intro] + [h + " " + p for h, p in sections]))
    expected = norm(POLICY)
    if got != expected:
        exp, act = expected.split(), got.split()
        for i, (a, b) in enumerate(zip(exp, act)):
            if a != b:
                sys.exit(f"FAIL: text differs at word {i}: expected {a!r}, got {b!r}")
        sys.exit(f"FAIL: length differs: expected {len(exp)} words, got {len(act)}")
    title = re.search(r"<title>(.*?)</title>", doc).group(1)
    if title != "Kumigen Privacy Policy":
        sys.exit(f"FAIL: title is {title!r}")
    print(f"ok: policy text matches exactly ({len(expected.split())} words), title is 'Kumigen Privacy Policy'")

main()
