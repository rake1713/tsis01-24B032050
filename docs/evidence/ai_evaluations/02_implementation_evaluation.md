My evaluation of exchange 2 (first version)

Used: the whole first version (JSON content in 3 languages, templates, build.py, CSS/JS, README). It is saved as it came from the AI under the tag `ai-first-output`.

What I checked: I built the site, opened every page in three languages on desktop and phone width, read every sentence against docs/facts.md and looked at the photo.

What I changed by hand (commit bc8c939 "Manual review of AI output"):
- the photo had a dark strip at the bottom because it was cropped with padding; I re-cropped the file (DEF-02)
- the wording about my city was not right
- in Russian the AI called the Activities page «Занятия»; I changed it to «Деятельность»
- several subject names did not match the real KBTU names

Not used: nothing was thrown away, but the AI said itself that it did not check the no-JS view and the live hosting; I checked those later (TC-04b, TC-07, TC-20).
