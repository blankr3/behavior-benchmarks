"""cross.svg -> cross.png, so phones and the GitHub app can show the chart. Needs Playwright (not stdlib):
uv run --with playwright python scripts/render_png.py   (first time: playwright install chromium)"""
import os
from playwright.sync_api import sync_playwright
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 980, 'height': 390}, device_scale_factor=2)
    g.goto('file://' + os.path.abspath(os.path.join(R, 'results/cross.svg'))); g.locator('svg').screenshot(path=os.path.join(R, 'results/cross.png'))
print('results/cross.png')
