// MIT. Compile a real Svelte server component; no client bundler or CDN.
import { readFile,writeFile,mkdir } from 'node:fs/promises';
import { compile } from 'svelte/compiler';
const source=await readFile(new URL('./App.svelte',import.meta.url),'utf8');
const compiled=compile(source,{generate:'server',filename:'App.svelte'});
if(compiled.warnings.length)throw new Error(JSON.stringify(compiled.warnings));
await mkdir(new URL('./dist/',import.meta.url),{recursive:true});
await writeFile(new URL('./dist/App.mjs',import.meta.url),compiled.js.code);
console.log('Compiled App.svelte for server rendering; no client hydration bundle.');
