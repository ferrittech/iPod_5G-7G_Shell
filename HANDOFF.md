# Handoff (31 Dec 2026, v22): footer, contact/support and commissions, awaiting approval
## Changed since v21
- Contact, support and footer are now one black, full-width footer (`index.html`, `style.css`). It shows on every homepage view.
- New page `commissions/index.html`. Linked from the footer, contact area and hero "Commission a build" button.
- Hero: that button now matches "Get the files". All three buttons have 3 px less side padding so they stay on one row at 1440 px.
- `scripts/build_site.py`: project pages get the black footer strip; sitemap includes `/commissions/`. Test count updated to match; `sitemap.xml` updated.
## Please check
- v21 had no text about labour, component costs and shipping, so that wording is new.
- Process steps on the commissions page are a draft. No prices, timelines, deposits or warranty are stated.
- Link label is spelled "More about personalised commissions".
## Tested
- Home, commissions and one project page at 1440x900, 390x844 and 320x640, using a fixture build. No page errors. The project page has 1 px sideways overflow at 320 px, also present in v21.
- 8 of 9 unit tests pass. The sanitiser test could not be run properly: `bleach` is not installed here and a stand-in was used. Sanitiser code is unchanged.
- No live repository build, real phone, Safari or Firefox test.
- Nothing committed, pushed or deployed.
