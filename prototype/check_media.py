"""Load every movement and its still picture, and draw a few. Run against the local server."""

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("http://127.0.0.1:8765/")
    result = page.evaluate("""async () => {
      const {movement,studio,PALETTE}=await import('/clay.js');
      const ids=Object.keys(await (await fetch('/moves.json')).json()).map(Number);
      const failed=[];
      const check=async id=>{
        try {
          const move=await movement(id), img=new Image();
          img.src='/move-'+id+'.webp';
          await img.decode();
          if(move.id!==id || !move.keys.length || !img.naturalWidth) throw 0;
        } catch {failed.push(id)}
      };
      for(let i=0;i<ids.length;i+=12) await Promise.all(ids.slice(i,i+12).map(check));
      // A barbell, a machine with cables, a band and the floor.
      const stage=await studio(), pen=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
      pen.canvas.width=pen.canvas.height=160;
      const drawn={};
      for(const id of [101,404,833,801]){
        const move=await movement(id);
        pen.clearRect(0,0,160,160);
        pen.drawImage(stage.draw(move,{u:move.mid,az:move.cam[0],elev:move.cam[1],size:160,
          role:()=>1,colours:PALETTE,lights:6}),0,0);
        const d=pen.getImageData(0,0,160,160).data;
        let solid=0,warm=0;
        for(let i=0;i<d.length;i+=4) if(d[i+3]>250){solid++;if(d[i]>1.6*d[i+2])warm++}
        drawn[id]=[solid,warm];
      }
      return {count:ids.length,failed,drawn,error:stage.gl.getError()};
    }""")
    print(result)
    assert result["count"] == 298 and not result["failed"] and not result["error"]
    assert all(solid > 1500 and warm > 300 for solid, warm in result["drawn"].values())
    browser.close()
