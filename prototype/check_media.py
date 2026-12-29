"""Load and decode a frame of every bundled loop. Run against the local server."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("http://127.0.0.1:8765/")
    result = page.evaluate("""async () => {
      const clips=await (await fetch('/loops.json')).json();
      const check=async id=>{
        const v=document.createElement('video');
        v.muted=true;
        try {
          await Promise.race([new Promise((resolve,reject)=>{
            v.onloadeddata=resolve;
            v.onerror=reject;
            v.src='/demo-'+id+'.mp4';
          }), new Promise((_,reject)=>setTimeout(reject,8000))]);
          return v.videoWidth>0 && v.duration>0 ? null : id;
        } catch {return id}
        finally {v.removeAttribute("src"); v.load()}
      };
      const failed=[];
      for(let i=0;i<clips.length;i+=6){
        failed.push(...(await Promise.all(clips.slice(i,i+6).map(check))).filter(Boolean));
      }
      return {count:clips.length,failed};
    }""")
    print(result)
    assert result == {"count": 298, "failed": []}
    browser.close()
