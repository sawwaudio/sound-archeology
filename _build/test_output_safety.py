"""Test SSA's live mix, independent returns and AXIOM tap in muted Chromium.

Run from the repo with a local server on 127.0.0.1:8757. Scratch audio and
scores use an isolated browser profile. No connection to external services.
"""
from math import isclose, log10
from shutil import which

from playwright.sync_api import sync_playwright


def test_output_safety():
    url = "http://127.0.0.1:8757/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"), args=[
            "--mute-audio", "--autoplay-policy=no-user-gesture-required",
        ])
        page = browser.new_page(service_workers="block")
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
        page.goto(url + "?lang=ja")
        report = page.evaluate("""async () => {
          const wait = ms => new Promise(done => setTimeout(done, ms));
          function fader(percent) {
            const input = document.getElementById('masterGain');
            input.value = percent; input.dispatchEvent(new Event('input'));
          }
          // Restoring the control by navigation may not dispatch an input event.
          document.getElementById('masterGain').value = 0;
          const c = await audio(), out = studio.monitor || studio.output;
          function meter(node) {
            const tap = c.createAnalyser();
            tap.fftSize = 2048;
            const samples = new Float32Array(tap.fftSize);
            node.connect(tap);
            return () => {
              tap.getFloatTimeDomainData(samples);
              return Math.max(...samples.map(Math.abs));
            };
          }
          const read = meter(out), gain = () => studio.output.gain.value;
          if (gain() !== 0) throw Error('restored mute ignored');
          const x = Float32Array.from({length:c.sampleRate},(_,i)=>.06*Math.sin(2*Math.PI*98*i/c.sampleRate));
          if (!await __looper.loadPCM(0,x,x,c.sampleRate)) throw Error('no loop');
          await wait(270);
          const mutedLoop = read();
          fader(20); await wait(250);
          const beforeLink = read();
          const [link, concurrent] = await Promise.all([sawwAxiomLink.ensure(), sawwAxiomLink.ensure()]);
          if (link !== concurrent || link.sources[0].node !== out || link.sink.gain.value !== 0)
            throw Error('AXIOM connection duplicated or not monitoring the protected signal');
          const vision = meter(link.sources[0].node);
          await wait(180);
          const loop = read(), loopTap = vision(), loopGain = gain();
          if (!link.core.getMetadata().playing) throw Error('missing loop transport');
          __looper.play(0);
          await c.suspend();
          __looper.play(0);
          await wait(240);
          const resumed = read(), resumedGain = gain();
          __looper.clear(0);
          await __daw.open();
          await __daw.add({t:'inst',id:'piano-36'},0,0);
          __daw.play(); await wait(220);
          const daw = read(), dawTap = vision(), dawGain = gain();
          if (!link.core.getMetadata().playing) throw Error('missing DAWW transport');
          fader(0); await wait(240);
          const mutedDaw = read();
          __daw.stop();
          // Rendering an input at monitor 0 must not permanently mute the clip.
          const passage = await __bufOf('ed37:open');
          if (!passage.getChannelData(0).some(v => Math.abs(v) > .0001)) throw Error('silent source');
          await __looper.loadPCM(0,x,x,c.sampleRate);
          __daw.state().playhead = 0;
          __daw.play();
          document.querySelector('[data-tab="inst"]').click();
          document.querySelector('#dawList .dawItem').click();
          sound(c,64,c.currentTime+.01,.8,.7);
          await wait(250);
          const mutedMix = read(), mutedTap = vision(), mutedGain = gain();
          __daw.stop(); __looper.clear(0);
          await wait(1100);
          fader(20); await wait(250);
          const item = document.querySelector('#dawList .dawItem:not(.on)');
          item.click(); await wait(220);
          const audition = read(), previewTap = vision();
          __daw.close(); await wait(250);
          const closed = read();
          return {mutedLoop,beforeLink,loop,loopTap,loopGain,resumed,resumedGain,
                  daw,dawTap,dawGain,mutedDaw,mutedMix,mutedTap,mutedGain,audition,previewTap,closed};
        }""")
        print("Monitor and AXIOM", report)
        assert not errors, errors
        for key in ("mutedLoop", "mutedDaw", "mutedMix", "mutedTap", "mutedGain", "closed"):
            assert report[key] < 1e-6, (key, report[key])
        for key in ("loopGain", "resumedGain", "dawGain"):
            assert isclose(report[key], .2, abs_tol=1e-5), (key, report[key])
        for key in ("loop", "resumed", "daw", "loopTap", "dawTap", "audition", "previewTap"):
            assert 1e-5 < report[key] <= 10**(-3/20)+1e-6
        for key in ("loop", "loopTap", "resumed"):
            assert isclose(report[key], report["beforeLink"], rel_tol=.03)
        assert isclose(report["dawTap"], report["daw"], rel_tol=.25)
        levels = page.evaluate("""async () => {
          const rows=[];
          for (const rate of [44100,48000,96000]) {
            const c = new OfflineAudioContext(2, rate*2, rate);
            const guard = createOutputLimiter(c);
            guard.output.connect(c.destination);
            for(let i=0;i<3;i++){
              const b = c.createBuffer(2, 2*rate, rate);
              for(let ch=0;ch<2;ch++){
                const x = b.getChannelData(ch);
                for(let n=0;n<x.length;n++){
                  const t=n/rate, amp=t<.4||t>1 ? (i?0:.1) : (ch ? .5 : 1);
                  x[n]=amp*Math.sin(2*Math.PI*500*t);
                }
                x[0]=ch?8:-8;
                x[Math.round(rate*.85)]=ch?-32:32;
              }
              const s=c.createBufferSource();s.buffer=b;
              s.connect(guard.input);s.start();
            }
            const result = await c.startRendering();
            for(let ch=0;ch<2;ch++){
              const x=result.getChannelData(ch);
              const peak=(a,b)=>x.subarray(a*rate,b*rate).reduce((m,n)=>Math.max(m,Math.abs(n)),0);
              rows.push([rate,ch,peak(0,2),peak(.33,.39),peak(.64,.8),peak(1.89,2)]);
            }
          }
          return rows;
        }""")
        for rate, channel, peak, quiet, combined, recovered in levels:
            print(rate, channel, "peak dBFS", round(20*log10(peak), 3),
                  "quiet, combined, recovered", quiet, combined, recovered)
            assert .6 < peak <= 10**(-3/20)+1e-6
            assert combined > .23
            for sample in (quiet, recovered):
                assert isclose(sample, .1, abs_tol=.005)
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    test_output_safety()
    print("SSA master mute, DAWW, looper, AXIOM and stereo output ceiling passed")
