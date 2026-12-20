// Usage: node extract.js index.html  -> prints {CONFIG,HOTELS,DAYS,PLACE_IDS} as JSON
const fs=require('fs');
const h=fs.readFileSync(process.argv[2],'utf8');
const a=h.indexOf('var CONFIG = {'), b=h.indexOf('/* ══════════════ HELPERS');
const code=h.slice(a,b);
const window={}, document={getElementById:()=>({})};
const out=new Function('window','document',code+';return {CONFIG,HOTELS,DAYS,PLACE_IDS};')(window,document);
process.stdout.write(JSON.stringify(out));
