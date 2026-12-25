# Lesson 17: Forest theme, parallax, a guided tour and a scripted chat

This lesson explains the add-ons in `docs/forest.css` and `docs/forest.js`, which every page loads. The site stays a static site: no build step, no server, no third-party requests.

## 1. Day and night forest (the theme switch)
The pages already used CSS variables like `--bg` and `--ink`. A theme is just a different set of values for those variables. `forest.css` defines one set for `data-theme="light"` (day forest) and one for `"dark"` (night forest). The switch at the top right only changes that one attribute on `<html>`; everything recolours itself. The map redraws because the dashboard already listened for that attribute.

**Privacy detail:** the choice is remembered in `sessionStorage` (key `forest-theme`), which lives in one tab and is deleted when it closes, so it carries across pages without a cookie or long-lived storage. The page address (`?theme=night`) still wins when present. We had first promised no storage at all, then changed the privacy label, the checker and the chat answer together so the promise stays true.

## 2. Parallax forest
Parallax means layers move at different speeds, which our eyes read as depth. `forest.js` draws four SVG layers (far hills, then three rows of pine trees) behind the page, generated from a seeded random function so the forest is the same every visit. On every scroll it works out how far down the page you are (0 to 1) and moves each layer up by `progress x its travel distance`: 40px for the farthest layer, 290px for the nearest. Near layers move more, so it feels like walking into the trees. Each layer is built taller than the screen so no gap shows. Stars, a moon and fireflies appear at night; a sun, clouds and pollen by day.

Care taken: the page uses `requestAnimationFrame` so scrolling stays smooth, and visitors who set "reduce motion" get a still forest. Content sits on a panel that is 88% opaque, so text stays readable.

## 3. Guided tour
A fixed bar at the bottom walks through each section: it scrolls to the heading, outlines it, and explains it. The last step of each page continues to the next page (`?tour=1` tells that page to start). Arrow keys and Escape work. The tour is only offered, never forced: a small invitation appears once on the home page. Because the site stores nothing, it cannot remember that you declined, so there is also a permanent Take the tour button.

## 4. Scripted chat
The chat is **not AI**. It is a list of questions with written answers (`KB` in `forest.js`). Typed text is lowercased and compared with each entry's keywords; the best match wins. Several answers use live numbers read from `data/summary.json`, a file from this same site, so they stay correct when the data is rebuilt. Because nothing you type is sent anywhere, the privacy label's promise holds.

## 5. Grid lines and the CRAP principles
CRAP is a set of four design principles: Contrast, Repetition, Alignment, Proximity. Here is how each shaped the lines:
- **Contrast.** Only three line weights exist, so each means something: a 2px dark rule opens a major section, a 1px dark line closes a table header, and a faint 1px line separates rows.
- **Repetition.** One 8px spacing unit and one 24px gap are used everywhere. The headline numbers use 1px gaps over a rule-coloured background, so every inner line is identical with no doubled borders.
- **Alignment.** All four pages now share one container width and gutter (before, the dashboard and the other pages differed), so cards and columns start on the same left edge.
- **Proximity.** A heading sits 8px from its intro and 64px from the previous section, so related things read as a group. The weekly chart got faint gridlines at 25, 50 and 75% and labelled peak and midpoint values.

## 6. Keeping the label true
`pipeline/check_privacy_label.py` now also scans our own `.js` files for storage or tracking APIs, and checks the tour and chat make no outgoing requests. Add a script that breaks a promise and the build fails.

## Try it
Change `--f4` in `forest.css` and watch the nearest trees recolour. Add a question to `KB` in `forest.js`. Add a step to `TOURS`.
