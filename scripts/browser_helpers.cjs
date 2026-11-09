const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require('playwright');
function executable(){
 if(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE)return process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE;
 if(fs.existsSync(chromium.executablePath()))return chromium.executablePath();
 const base=path.join(require('node:os').homedir(),'Library/Caches/ms-playwright');
 if(fs.existsSync(base))for(const name of fs.readdirSync(base).filter(n=>n.startsWith('chromium-')).sort().reverse()){
  const candidate=path.join(base,name,'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing');
  if(fs.existsSync(candidate))return candidate;
 }
 throw new Error('Install Chromium with: cd scripts && npx playwright install chromium');
}
module.exports={launch:()=>chromium.launch({headless:true,executablePath:executable()}),base:process.env.AQUASIGHT_DEMO_URL||'http://127.0.0.1:8018'};
