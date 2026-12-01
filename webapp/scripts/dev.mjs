// Accept both Next.js CLI options and the workspace preview launcher's options.
import {spawn} from "node:child_process";
const args=process.argv.slice(2).filter(s=>s!=="--strictPort").map(s=>s==="--host"?"--hostname":s);
const child=spawn(process.execPath,["node_modules/next/dist/bin/next","dev","--webpack",...args],{stdio:"inherit"});
for(const sig of ["SIGINT","SIGTERM"])process.on(sig,()=>child.kill(sig));
child.on("exit",code=>process.exit(code??1));
