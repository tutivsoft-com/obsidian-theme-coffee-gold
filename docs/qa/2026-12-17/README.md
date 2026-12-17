# Coffee Gold browser checks, 17 December 2026

All eight combinations passed in headless Chromium 151.0.7922.34 with the installed Obsidian 1.15.1 stylesheet. The [fixture](../../../tests/browser_smoke.py) loads each version separately, switches between dark and light, and uses a 640 px desktop layout and a 390 px mobile layout with the is-mobile class.

The five Python unit tests passed for the next source. They cover CSS parsing, contrast, focus, mobile padding and source metadata. The browser checks exercised both root 3.7.2 and next 3.7.3. Their stylesheets differ only in the version comment, so the screenshots below show 3.7.3 once per layout and mode.

| State | Desktop dark | Desktop light | Mobile dark | Mobile light |
| --- | --- | --- | --- | --- |
| Reading and links | [dark](desktop-dark-note.png) | [light](desktop-light-note.png) | [dark](mobile-dark-note.png) | [light](mobile-light-note.png) |
| Editor selection | [dark](desktop-dark-editor.png) | [light](desktop-light-editor.png) | [dark](mobile-dark-editor.png) | [light](mobile-light-editor.png) |
| Folder menu | [dark](desktop-dark-menu.png) | [light](desktop-light-menu.png) | [dark](mobile-dark-menu.png) | [light](mobile-light-menu.png) |
| Rename dialog | [dark](desktop-dark-modal.png) | [light](desktop-light-modal.png) | [dark](mobile-dark-modal.png) | [light](mobile-light-modal.png) |
| Corrected input | [dark](desktop-dark-field.png) | [light](desktop-light-field.png) | [dark](mobile-dark-field.png) | [light](mobile-light-field.png) |

The fixture checks hover colors and local hash navigation, unresolved links, sidebar border width, keyboard selection and replacement, mobile padding, and keyboard focus in the workspace, menu and dialog. Submitting a blank required field returns focus to it. A corrected value is submitted in memory. All 20 captures were reviewed.

These are synthetic HTML controls with layout scaffolding. Native Obsidian, vault operations, touch keyboards and device rendering remain unverified in this run. See the [earlier Windows app check](../2026-11-24/README.md) for the published version.

## Repeat from the repository root

Use a local Obsidian application archive containing app.css and package.json. The script reads these in memory and runs the browser offline. The optional screenshots argument saves next-source images.

~~~sh
python -B -m unittest discover -s tests
python -m pip install playwright==1.62.0
python -m playwright install chromium
python -B tests/browser_smoke.py "path/to/obsidian-1.15.1.asar" --screenshots .warning-smoke
~~~
