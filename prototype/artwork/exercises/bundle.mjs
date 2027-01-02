// node bundle.mjs /path/to/tenset   Bundles dump.ts into dump.js in the current folder.
import { build } from 'esbuild'
import path from 'node:path'
const T=path.resolve(process.argv[2]), here=import.meta.dirname, h=here+'/shim'
await build({entryPoints:[here+'/dump.ts'],bundle:true,platform:'node',format:'esm',outfile:'dump.js',nodePaths:[T+'/node_modules'],
 alias:{'react':h+'/react.js','react/jsx-runtime':h+'/jsx-runtime.js','@t':T+'/src'},jsx:'automatic',logLevel:'error',banner:{js:"import {createRequire} from 'node:module';const require=createRequire(import.meta.url);"}})
