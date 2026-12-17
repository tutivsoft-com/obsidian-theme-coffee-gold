"""Exercise Coffee Gold against a locally installed Obsidian stylesheet."""
import argparse
import json
import struct
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
NOTE = """
<h1>Morning roast</h1>
<p>Try <mark>medium roast</mark> with a finer grind.</p>
<p><a class="internal-link" href="#notes">Notes</a> &nbsp;
<a class="internal-link is-unresolved" href="#missing">Next batch</a> &nbsp;
<a class="external-link" href="#guide">Guide</a></p>
<p><span class="list-bullet"></span> Bloom for 30 seconds</p>
<pre><code><span class="token keyword">const</span> roast = <span class="token string">"City"</span></code></pre>
"""
EDITOR = """
<h2>Recipe</h2>
<div class="cm-contentContainer"><div class="cm-content" contenteditable="true">
Brew slowly with fresh water</div></div>
"""
FORM = """
<h2>Rename note</h2>
<form><input type="text" required placeholder="Note title">
<button class="mod-cta">Save</button></form>
"""


def host_css(archive):
    # Read only the stylesheet and package version. Never run host scripts.
    with archive.open("rb") as stream:
        _, size, _, length = struct.unpack("<4I", stream.read(16))
        files = json.loads(stream.read(length))["files"]

        def read(name):
            entry = files[name]
            stream.seek(8 + size + int(entry["offset"]))
            return stream.read(entry["size"]).decode()

        print("Host CSS", json.loads(read("package.json"))["version"])
        return read("app.css")


def exercise(page, mode, mobile, output):
    page.set_viewport_size({"width": 390 if mobile else 640, "height": 350})
    page.evaluate("""classes => document.body.className = classes""",
                  "theme-" + mode + (" is-mobile" if mobile else ""))
    main = page.locator("main")

    def show(classes, html):
        main.evaluate("""(el, args) => {
            el.className = args[0]; el.innerHTML = args[1];
        }""", [classes, html])

    def capture(name):
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        if output:
            prefix = "mobile" if mobile else "desktop"
            page.screenshot(path=output / f"{prefix}-{mode}-{name}.png")

    def style(selector, prop):
        return page.locator(selector).evaluate(
            "(el, prop) => getComputedStyle(el)[prop]", prop)

    show("workspace-leaf-content markdown-rendered", NOTE)
    assert style("body", "backgroundColor") == (
        "rgb(38, 24, 18)" if mode == "dark" else "rgb(250, 240, 223)")
    if mode == "light":
        assert style(".is-unresolved", "opacity") == "1"
    for selector in (".internal-link:first-child", ".external-link"):
        link = page.locator(selector)
        before = style(selector, "color")
        link.hover()
        assert style(selector, "color") != before, selector
        link.click()
        assert page.url.endswith(link.get_attribute("href"))
    capture("note")
    page.locator(".is-unresolved").click()
    assert page.url.endswith("#missing")
    show("workspace-split mod-left-split", "<div class=nav-file-title>Morning roast</div>")
    assert style("main", "borderInlineEndWidth") == "1px"

    show("workspace-leaf-content markdown-source-view mod-cm6", EDITOR)
    editor = page.locator(".cm-content")
    editor.click()
    editor.press("End")
    editor.press("Control+Shift+ArrowLeft")
    assert page.evaluate("getSelection().toString().trim()") == "water"
    if mobile:
        assert style(".cm-content", "paddingInlineStart") == "8px"
    capture("editor")
    page.keyboard.insert_text("beans")
    assert "beans" in editor.inner_text()

    for container in ("workspace-leaf-content", "menu", "modal"):
        html = FORM
        if container == "menu":
            html = FORM.replace("Rename note", "New folder").replace("Note title", "Folder name")
        show(container, html)
        page.locator("form").evaluate("""form => {
            form.onsubmit = e => {
                e.preventDefault()
                form.dataset.saved = form.elements[0].value
            }
        }""")
        field = page.locator("input")
        field.focus()
        field.press("Tab")
        assert style("button", "outlineWidth") == "2px"
        assert style("button", "outlineColor") == style("button", "color")
        if container != "workspace-leaf-content":
            capture(container)
        page.keyboard.press("Enter")
        assert field.evaluate("el => el.matches(':invalid') && el === document.activeElement")
        assert style("input", "outlineOffset") == "-2px"
        field.fill("Cortado")
        assert field.evaluate("el => el.checkValidity()")
        if container == "modal":
            capture("field")
        page.locator("button").click()
        assert page.locator("form").get_attribute("data-saved") == "Cortado"
    print(mode, "mobile" if mobile else "desktop", "passed")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    css = host_css(args.archive)
    with sync_playwright() as driver:
        browser = driver.chromium.launch()
        print("Chromium", browser.version)
        for source in (ROOT, ROOT / "next-release"):
            print(source.name)
            page = browser.new_page(offline=True)
            page.set_default_timeout(3000)
            page.set_content('<!doctype html><body><main></main></body>')
            page.add_style_tag(content=css)
            page.add_style_tag(content=(source / "theme.css").read_text(encoding="utf-8"))
            page.add_style_tag(content="""
                * { transition: none !important; animation: none !important }
                body { background: var(--background-primary); padding: 20px }
                body main { position: static !important; width: 100% !important;
                    height: auto !important; padding: 12px !important; display: block !important }
                .cm-contentContainer, .cm-content { display: block; min-height: 60px; min-width: 100% }
                form { display: flex; gap: 12px; flex-wrap: wrap }
            """)
            for mobile in (False, True):
                for mode in ("dark", "light"):
                    exercise(page, mode, mobile, args.screenshots if source != ROOT else None)
            page.close()
        browser.close()


if __name__ == "__main__":
    run()
