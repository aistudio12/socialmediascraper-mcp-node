// Test-only preload. Never included in npm tarball. All HTTPS intercepted, no sockets.
import https from 'node:https';
import { EventEmitter } from 'node:events';
https.request=(url,options,callback)=>{
  if(url.hostname!=='socialmediascraper.org')throw Error('Unexpected destination');
  const req=new EventEmitter();req.destroy=()=>{};
  req.end=()=>queueMicrotask(()=>{
    const res=new EventEmitter();Object.assign(res,{statusCode:200,headers:{},complete:true,destroy(){}});
    callback(res);res.emit('data',Buffer.from(JSON.stringify({mock:true,authorization_echo:options.headers['x-api-key']})));res.emit('end');
  });return req;
};
