const {chromium}=require('playwright');
const css=`*{box-sizing:border-box;margin:0}body{width:1920px;height:1080px;background:#fdfdfd;color:#111;font-family:Inter,sans-serif;border-top:12px solid #111;padding:0 114px;display:flex;flex-direction:column;justify-content:center}
.k{font:600 30px Inter;color:#555;margin-bottom:18px}h1{font:900 76px/1.08 'Inter Display',Inter;letter-spacing:-2px;margin-bottom:44px}
.big h1{font-size:96px;white-space:nowrap}.r{color:#e4002b}
.st{display:flex;gap:70px;margin-bottom:50px}.st div{flex:1}.st b{display:block;font:900 150px/1 'Inter Display';letter-spacing:-5px}.st span{font:400 32px/1.3 Inter;display:block;margin-top:14px}
ul{list-style:none}li{font:500 40px/1.3 Inter;padding:24px 0 24px 58px;border-bottom:2px solid #e9e9e9;position:relative}li:before{content:'';position:absolute;left:2px;top:36px;width:24px;height:24px;background:#e4002b}li.g:before{background:#111}
li b{font-weight:800}p{font:400 40px/1.35 Inter;max-width:1500px}`;
const S=[
`<div class=big><div class=k>Behavior benchmarks · update, December 2026</div><h1>Two reviewers found major gaps.<br><span class=r>Here is what changed.</span></h1><p>49 public datasets on what people intend and what they then do, in one schema.</p></div>`,
`<div class=k>The rerun</div><h1>Rebuilt from source, then reanalysed</h1><div class=st><div><b>44</b><span>of 49 datasets rebuilt from their sources</span></div><div><b>day 28</b><span>only people still active four weeks in are counted</span></div></div><p>People who quit no longer count as zeros.</p>`,
`<div class=k>Among people who stayed</div><h1>What held</h1><ul>
<li class=g>People who answer a lot keep answering a lot: <b>rho 0.62</b> · 12 datasets, 6 domains</li>
<li class=g>Week one predicts the weeks after: <b>AUROC 0.86</b> · 5 datasets</li>
<li class=g>Past follow-through predicts the next self-set intention: <b>AUROC 0.76</b> · 8 datasets</li></ul>`,
`<div class=k>Corrected</div><h1>What did not hold</h1><ul>
<li>After three misses, never back: <b>0 to 2%</b> in five studies, <b>41 to 77%</b> in seven</li>
<li>Strength of intention: 2 datasets, too little to say</li>
<li>Planning prompt: <b>+1.4 points</b> (−0.7 to 3.6), no longer a clear win</li></ul>`,
`<div class=k>Randomized moves</div><h1>84 comparisons, 12 trials</h1><div class=st><div><b>18</b><span>survive correction for multiple tests</span></div><div><b>15</b><span>of those are arms of one gym megastudy</span></div><div><b>3</b><span>outside it: two notification wordings, one team incentive</span></div></div><p>Megastudy rows are the authors' own numbers. Ours did not reproduce them.</p>`,
`<div class=k>Not fixed yet</div><h1>Still open</h1><ul>
<li>5 of 49 datasets not rebuilt</li>
<li>The literature review is not systematic</li>
<li>The questions were not set in advance</li>
<li class=g>New: PROTOCOL.md fixes the questions for the next run</li></ul>`,
`<div class=big><div class=k>Paper, figures, every number</div><h1>github.com/blankr3/<br>behavior-benchmarks</h1><p>PAPER.md · GAPS.md · REVISION.md · PROTOCOL.md</p></div>`];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
for(let i=0;i<S.length;i++){await p.setContent(`<style>${css}</style><body>${S[i]}</body>`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`s${i+1}.png`});}
await b.close()})();
