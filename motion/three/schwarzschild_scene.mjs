import {fragmentShader} from './schwarzschild_shader.mjs';
import {cameraPose,trace} from './schwarzschild_ray.mjs';
const seed=Number(new URLSearchParams(location.search).get('seed')||718201),canvas=document.querySelector('#view');
canvas.width=innerWidth;canvas.height=innerHeight;
const gl=canvas.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true,alpha:false});
if(!gl)throw Error('WebGL2 unavailable');
function compile(kind,s){const sh=gl.createShader(kind);gl.shaderSource(sh,s);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));return sh;}
const pr=gl.createProgram();gl.attachShader(pr,compile(gl.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(p*2.-1.,0.,1.);}'));gl.attachShader(pr,compile(gl.FRAGMENT_SHADER,fragmentShader));gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pr));
gl.useProgram(pr);gl.bindVertexArray(gl.createVertexArray());
const loc=n=>gl.getUniformLocation(pr,n),u1=(n,v)=>gl.uniform1f(loc(n),v),u2=(n,v)=>gl.uniform2fv(loc(n),v),u3=(n,v)=>gl.uniform3fv(loc(n),v),ui=(n,v)=>gl.uniform1i(loc(n),v);
function settings(p){
 u2('uRes',[canvas.width,canvas.height]);u3('uCam',p.pos);u3('uRight',p.right);u3('uUp',p.up);u3('uFwd',p.fwd);
 for(const [n,v] of Object.entries({uTime:p.time*1.8,uExposure:1.75,uDisk:1,uDepth:3,uDiskTemp:5350,uTurb:.92,uTurbScale:.9,uDoppler:1,uGravRed:1,uBeamPow:2.8,uBeamOn:1,uShift:1,uFocal:p.focal,uSeed:seed%997}))u1(n,v);
 ui('uSteps',600);ui('uProbe',0);
}
const target=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,target);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,target,0);if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Probe framebuffer invalid');gl.bindFramebuffer(gl.FRAMEBUFFER,null);
const UV=[[0,0],[.025,0],[.11,0],[-.12,0],[0,.18],[0,-.18],[.24,.24],[-.24,-.24],[.05,.13]];
function probe(p){
 settings(p);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,1,1);ui('uProbe',1);const pix=new Uint8Array(4),rows=[];
 const crit=3*Math.sqrt(3)/2;const radialUV=[.9,1.1].map(k=>[Math.tan(Math.asin(k*crit*Math.sqrt(1-1/p.r)/p.r))/p.focal,0]);
 for(const uv of [...UV,...radialUV]){u2('uProbeUV',uv);gl.drawArrays(gl.TRIANGLES,0,3);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pix);const gpu={status:pix[0]>127?'capture':pix[1]>127?'escape':'limit',firstHit:pix[2]*14/255};rows.push({uv,gpu,cpu:trace(p,uv,.015,3)});}
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);ui('uProbe',0);return rows;
}
let last=-1;
window.probeFrame=(n,style='push')=>probe(cameraPose(seed,n,style));
window.frame=(n,style='push')=>{const pose=cameraPose(seed,n,style);settings(pose);gl.viewport(0,0,canvas.width,canvas.height);gl.drawArrays(gl.TRIANGLES,0,3);gl.finish();if(gl.getError()!==gl.NO_ERROR)throw Error('Render failed');const jpeg=canvas.toDataURL('image/jpeg',.95).split(',')[1];return {jpeg,frame:n,seed,pose,rays:probe(pose),renderer:'webgl2-fullscreen',triangles:1};};
window.ready=true;
const VERSION='schwarzschild-disk-v1';
window.setup=q=>{
 if(q?.schwarzschild_route!==VERSION||q.scene!=='blackhole'||q.location!=='space'||q.actor_profile||q.crowd_count||q.wet||q.parked||q.layout!==seed||!Number.isInteger(q.blackhole_group)||!['push','arc','pull'].includes(q.blackhole_style))throw Error('Unverified Schwarzschild illustration plan');
 return {actor:null,world:VERSION+'-'+seed+'-'+q.blackhole_group,seed,version:VERSION,style:q.blackhole_style,source:'3f11f729741bc62966dfbb029b9db633febb9b26',shader:'schwarzschild-orbit-rk4',normalizedRs:1,disk:[3,14],raySteps:600};
};
window.previousBlackholeState=(q,n)=>{window.setup(q);return cameraPose(seed,n,q.blackhole_style);};
window.drawFrame=(q,i,offset)=>{const m=window.setup(q),n=i+offset,r=window.frame(n,q.blackhole_style);return {...r,actor:null,world:m.world,pos:{x:r.pose.pos[0],y:r.pose.pos[1],z:r.pose.pos[2]},illustration:true};};
