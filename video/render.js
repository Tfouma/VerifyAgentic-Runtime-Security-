// Step 2 of the video build: draw every frame of film.html and encode the MP4.
//
//   node video/render.js                 -> video/out/apic-verify-demo.mp4
//   node video/render.js video/demobank  -> video/demobank/out/<meta.json output>.mp4
//   node video/render.js --stills 10,40  -> PNG stills at those seconds (quick check)
//
// Needs Playwright with Chromium and ffmpeg on PATH. Run `python3 -m video.build_audio` first.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const STORY = path.resolve(process.argv.slice(2).find(a => !a.startsWith('--') && !/^[\d.,]+$/.test(a)) || __dirname);
const OUT = path.join(STORY, 'out');
const META = fs.existsSync(path.join(STORY, 'meta.json')) ? JSON.parse(fs.readFileSync(path.join(STORY, 'meta.json'), 'utf8')) : {};
const NAME = META.output || 'apic-verify-demo.mp4';
const FPS = 25;

(async () => {
  const tl = JSON.parse(fs.readFileSync(path.join(OUT, 'timeline.json'), 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('file://' + path.join(STORY, 'film.html'));
  await page.evaluate(t => window.init(t), tl);

  const si = process.argv.indexOf('--stills');
  if (si > 0) {
    for (const s of process.argv[si + 1].split(',').map(Number)) {
      await page.evaluate(t => window.render(t), s);
      await page.screenshot({ path: path.join(OUT, `still-${s}.png`) });
    }
    console.log('stills done', errors);
    await browser.close();
    return;
  }

  const wav = path.join(OUT, 'narration.wav');
  const args = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-'];
  const music = path.join(OUT, 'music.wav');
  const noMusic = process.argv.includes('--no-music');
  if (fs.existsSync(wav) && fs.existsSync(music) && !noMusic) {
    // Voice in the centre, the ducked music bed (video/music.py) underneath, then one loudness pass.
    args.push('-i', wav, '-i', music, '-filter_complex',
      '[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:normalize=0:duration=first,' +
      'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]',
      '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', '192k');
  } else if (fs.existsSync(wav)) {
    args.push('-i', wav, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k');
  }
  args.push('-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
            '-shortest', path.join(OUT, NAME));
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  const frames = Math.ceil(tl.duration * FPS);
  for (let f = 0; f < frames; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % (FPS * 10) === 0) console.log(`frame ${f}/${frames}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('done', errors.length ? errors : 'no page errors');
})();
