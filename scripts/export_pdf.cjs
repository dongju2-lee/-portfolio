// Set PLAYWRIGHT_MODULE to an existing installation when not locally installed.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const fs=require('node:fs');
(async()=>{
  const root=path.resolve(__dirname,'..');
  const browser=await chromium.launch({headless:true});
  try {
    const page=await browser.newPage();
    await page.emulateMedia({media:'print',reducedMotion:'reduce'});
    await page.goto(pathToFileURL(path.join(root,'tmp/pdfs/portfolio-print.html')).href);
    await page.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()));});
    const layout=await page.evaluate(()=>{
      const results=[];
      for(const [index,sheet] of [...document.querySelectorAll('.sheet')].entries()){
        const body=sheet.querySelector('.page-body');
        if(body.scrollHeight>body.clientHeight+2)sheet.classList.add('compact');
        const last=body.lastElementChild.getBoundingClientRect();
        const box=body.getBoundingClientRect();
        const excess=Math.max(body.scrollHeight-body.clientHeight,last.bottom-box.bottom);
        const horizontal=[...body.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>box.right+2);
        results.push({page:index+1,compact:sheet.classList.contains('compact'),overflow:Math.round(excess),horizontal:horizontal.length});
      }
      return results;
    });
    fs.writeFileSync(path.join(root,'tmp/pdfs/layout-check.json'),JSON.stringify(layout,null,2));
    console.log(`Checked ${layout.length} print pages; ${layout.filter(x=>x.compact).length} compact layouts.`);
    if(layout.some(x=>x.overflow>2||x.horizontal))throw new Error('Print layout overflow; review layout-check.json');
    const out=path.join(root,'output/pdf');fs.mkdirSync(out,{recursive:true});
    await page.pdf({path:path.join(out,'Yoonjung_Lee_Portfolio.pdf'),printBackground:true,preferCSSPageSize:true,tagged:true,outline:true});
    const downloads=path.join(root,'site/assets/downloads');
    fs.mkdirSync(downloads,{recursive:true});
    fs.copyFileSync(path.join(out,'Yoonjung_Lee_Portfolio.pdf'),path.join(downloads,'Yoonjung_Lee_Portfolio.pdf'));
    console.log('Saved output/pdf/Yoonjung_Lee_Portfolio.pdf');
  }finally{await browser.close();}
})();
