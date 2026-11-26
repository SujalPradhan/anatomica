import {NodeIO} from '@gltf-transform/core';
import {EXTMeshoptCompression,KHRMeshQuantization} from '@gltf-transform/extensions';
import {getBounds} from '@gltf-transform/functions';
import {MeshoptDecoder} from 'meshoptimizer';
import fs from 'fs';
import path from 'path';
const root=path.resolve(process.argv[2]);
await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions([EXTMeshoptCompression,KHRMeshQuantization]).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const doc=await io.read(root+'/app/public/models/body.glb');
const out={};
for(const n of doc.getRoot().listNodes()){if(!n.getMesh())continue;const b=getBounds(n);out[n.getName()]={min:b.min,max:b.max}}
fs.writeFileSync(root+'/tools/body/geom_final.json',JSON.stringify(out));
console.log(Object.keys(out).length);
