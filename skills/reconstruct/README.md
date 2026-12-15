# Traceframe

Select Traceframe in a code-enabled session. Attach the reference or paste an authorized URL. Try “Rebuild the attached switch. Show each stage, verify the click and keyboard states, and flag anything you cannot attribute.”

The agent interprets the reference, researches sources, writes the claims and implements the design. The included Python tools capture evidence, measure pixels, assemble the agent's code and check citation structure. They do not identify arbitrary designs or establish that a citation supports a sentence on their own.

## Package layout

    traceframe/
      plugin.json
      assets/{light,dark}.svg
      skills/reconstruct/
        SKILL.md            agent workflow and evidence rules
        README.md           this guide
        scripts/trace.py    web, files, frames and diff
        scripts/region.py   colour bounds and centroid
        scripts/build.py    stage compiler and report
        scripts/test.py     offline checks
        example/
          reference.html    original fixture
          actions.json      replay
          original/ rebuild/   numbered browser snapshots
          check{0,2,4}/     pixel comparisons
          track.json        colour measurements
          claims.json       evidence ledger
          stages.json       cumulative source
          stage-00.html … stage-03.html
          index.html        interactive report

## Setup

Extract the archive and work from traceframe/skills/reconstruct. The prebuilt example needs only a browser. Open example/index.html, or serve just the example directory with the command below and visit http://127.0.0.1:8034/ . Stop with Ctrl+C.

    python -m http.server 8034 --bind 127.0.0.1 --directory example

For fresh analysis use Python 3.11+ and a trusted isolated workspace. Install FFmpeg and ffprobe for recordings. The web command uses system chromium on PATH when present, otherwise Playwright's Chromium. Respect browser policies. Limit access to trusted networks and avoid privileged sessions.

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install "Pillow>=12.1" playwright
    python -m playwright install chromium
    python scripts/test.py

## Worked example

Open reference.html and toggle Live monitor. Inspect original/0.json for layout and original/1.json for the transition. In index.html select Canvas, Panel, Control and Motion. Click the switch and press Space. The report below the viewer links the measured travel, CSS mechanism, uncertain spacing inference and remaining differences to their evidence. stage-03.html runs independently. To repeat with the server above in another terminal, use fresh output paths.

    python scripts/build.py example --draft
    python scripts/trace.py web run/ref http://127.0.0.1:8034/reference.html --width 560 --height 300 --actions example/actions.json
    python scripts/trace.py web run/new http://127.0.0.1:8034/stage-03.html --width 560 --height 300 --actions example/actions.json
    for i in 0 2 4; do python scripts/trace.py diff run/check$i run/ref/$i.png run/new/$i.png; done
    python scripts/region.py 340,130,412,170 white run/ref/0.png run/ref/2.png > run/track.json
    python scripts/build.py example

The final command restores the packaged report using its original captures. To issue a new report, copy the project, replace corresponding evidence directories and track.json with the new results and review claims before compiling. Browser timing and installed fonts may change the measurements.

## Other inputs

    python scripts/trace.py images run/stills start.png end.png
    python scripts/trace.py video run/movie demo.mp4 --limit 90
    python scripts/region.py 0,0,200,120 '#67f5cc' run/movie/f*.png --tolerance 8 > run/motion.json
    python scripts/trace.py web run/live https://example.org --selector 'main,main *'

Use new output folders. Video defaults to the first 120 decoded frames. Match f000001.png to frames[0] in video.json only after checking counts, order and timestamps. Probe output may include extra frames. Treat missing or ambiguous times as unknown. Region counts fully opaque pixels within per-channel tolerance and averages their integer coordinates. Colour collisions and compression can skew results. Images use the first frame per file, decoded RGBA without colour profile or EXIF orientation correction. Histograms above 65,536 distinct values are omitted. Diff requires equal dimensions and reports any RGBA change, per-channel mean absolute error and a brightest-channel error mask. Bounds exclude the bottom and right edges.

Web actions are JSON arrays as in example/actions.json. Additional forms include ["hover","button"], ["focus","input"], ["wheel",0,300], ["drag","#a","#b"], ["wait",600] and ["sample"]. Each records state then a screenshot except sample which only records state. These are sequential captures. The DOM and PNG may represent different instants. Inspect only permitted pages and review actions before replay. Snapshots include up to 250 matched nodes, 100 animations and 30 keyframes each. Parent and target indexes refer to the selection. Cross-origin frames, shadow trees, inaccessible sources, minification and canvas or video content may conceal implementation. Network paths can contain sensitive data. Review and redact before delivery.

## Authoring a new project

Create a fresh directory with stages.json, claims.json and local evidence. Use the example as a schema. Each stage appends css and js and optionally replaces body. Keep strings trusted and omit enclosing style/script tags. The viewer uses a sandboxed iframe. Open the standalone stage to check features restricted there. Build overwrites generated HTML. Use --draft while iterating, then run without it to validate sources and emit the report. Source links open whole files with the locator printed in the report. JSON pointers use slash-separated paths, text uses #L followed by a one-based line. Keep source files local to the project. Documentation URLs are checked for HTTPS syntax only. Review substance manually.

## Primary references

- [CSSOM resolved styles](https://drafts.csswg.org/cssom/#dom-window-getcomputedstyle) and [Web Animations](https://drafts.csswg.org/web-animations-1/)
- [CSS transitions](https://drafts.csswg.org/css-transitions-2/), [Selectors](https://drafts.csswg.org/selectors-4/) and [CSS easing](https://drafts.csswg.org/css-easing-1/)
- [Playwright actions](https://playwright.dev/python/docs/input) and [screenshots](https://playwright.dev/python/docs/screenshots)
- [FFmpeg](https://ffmpeg.org/ffmpeg.html) and [ffprobe](https://ffmpeg.org/ffprobe.html)
- [Pillow ImageChops](https://pillow.readthedocs.io/en/stable/reference/ImageChops.html) and [Image](https://pillow.readthedocs.io/en/stable/reference/Image.html)
