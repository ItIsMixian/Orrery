const fs=require('node:fs'),path=require('node:path');
const sharp=require('sharp');
(async()=>{for(const file of fs.readdirSync(__dirname).filter(n=>/^orrery-er-.*\.svg$/.test(n))){await sharp(path.join(__dirname,file),{density:120}).resize({width:1800}).png().toFile(path.join(__dirname,file.replace('.svg','.png')))}console.log('ER PNG files regenerated. Visual review still required.');})().catch(error=>{console.error(error.message);process.exitCode=1});
