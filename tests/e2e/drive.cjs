// Drive the recorder page in Chrome. The microphone is a file (Chrome fake audio capture).
// Use: node tests/e2e/drive.cjs REPO RECORDER_URL FAKE_DIR SHOTS_DIR c1 c2 ...
// The audio sandbox is off in this test browser only: with it, Chrome cannot read the capture file.
const path = require("path");
const puppeteer = require(path.join(process.argv[2], "node_modules/puppeteer-core"));
const [, , , url, fake, shots, ...cues] = process.argv;
(async () => {
  for (const cue of cues) {
    const browser = await puppeteer.launch({
      executablePath: process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: true,
      args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream", `--use-file-for-fake-audio-capture=${fake}/${cue}.capture.wav%noloop`,
             "--autoplay-policy=no-user-gesture-required", "--window-size=1500,900", "--mute-audio", "--disable-features=AudioServiceSandbox"],
      defaultViewport: { width: 1500, height: 900 },
    });
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", e => errors.push(String(e)));
    await page.goto(`${url}#${cue}`);
    await page.waitForSelector("body[data-state=idle]");
    const before = await page.evaluate(c => ((takes[c] || {}).takes || []).length, cue);
    await page.keyboard.press("r");
    await page.waitForSelector("body[data-state=recording]", { timeout: 15000 });
    await new Promise(r => setTimeout(r, 900));
    if (cue === "c1" || cue === "c8") await page.screenshot({ path: `${shots}/recording-${cue}.png` });
    if (cue === "c8") { await page.waitForSelector("body[data-state=over]", { timeout: 15000 }); await page.screenshot({ path: `${shots}/over-${cue}.png` }); }
    await page.waitForFunction((c, n) => document.body.dataset.state === "idle" && ((takes[c] || {}).takes || []).length > n, { timeout: 30000 }, cue, before);
    const note = await page.evaluate(() => document.getElementById("note").textContent);
    if (cue === "c8") await page.screenshot({ path: `${shots}/after-${cue}.png` });
    if (cue === "c1") {                      // keyboard: listen, stop, choose take 1, go to the next cue
      await page.keyboard.press(" "); await page.waitForSelector("body[data-state=listening]"); await page.keyboard.press("Escape");
      await page.keyboard.press("1"); await page.keyboard.press("ArrowDown");
      const on = await page.evaluate(() => document.querySelector(".cue.on b").textContent);
      console.log("keys: listen ok, next cue selected:", on);
    }
    console.log(cue, "|", note, errors.length ? "| ERRORS " + errors.join("; ") : "");
    await browser.close();
  }
})().catch(e => { console.error(e); process.exit(1); });
