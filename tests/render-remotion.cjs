// Copy this file and the starter index.tsx to a separate, version-matched test project.
const {bundle}=require('@remotion/bundler');
const {selectComposition,renderStill,renderMedia}=require('@remotion/renderer');
const path=require('node:path');
const fs=require('node:fs');
async function main(){
  const destination = path.resolve('proof');
  fs.mkdirSync(destination);
  const serveUrl=await bundle({entryPoint:path.resolve('index.tsx')});
  const browserExecutable=process.env.CHROME_PATH||undefined;
  const inputProps={};
  const options={serveUrl,browserExecutable,inputProps};
  const composition=await selectComposition({...options,id:'Signal'});
  if(composition.durationInFrames!==120||composition.fps!==30) throw Error('Unexpected registration');
  await renderStill({...options,composition,frame:60,output:path.join(destination,'frame.png')});
  await renderMedia({...options,composition,codec:'h264',concurrency:2,outputLocation:path.join(destination,'signal.mp4')});
  console.log('Rendered Signal',composition.width,composition.height,composition.durationInFrames);
}
main().catch(e=>{console.error(e);process.exitCode=1});
