/** Actual depth-buffer visibility diagnostic for one character, in its exact
 * evaluated scene/camera. Low resolution, no animation or scene substitution.
 * World's real shaders, alpha masks, and vertex deformation write depth only.
 * Count the actor's visible silhouette against its unobstructed silhouette.
 * This is a sampled QA gate, not a general camera collision solver. */
export function createCameraVisibility(T,renderer,scene,camera,model){
 if(model.parent!==scene)throw Error('Expected direct scene child for visibility probe');
 const width=96,height=170,target=new T.WebGLRenderTarget(width,height),white=new T.MeshBasicMaterial({color:0xffffff});
 const pixels=new Uint8Array(width*height*4),black=new T.Color(0);
 const count=()=>{renderer.readRenderTargetPixels(target,0,0,width,height,pixels);let n=0;for(let i=0;i<pixels.length;i+=4)if(pixels[i]>160&&pixels[i+1]>160&&pixels[i+2]>160)n++;return n;};
 return {
  measure(){
   const oldTarget=renderer.getRenderTarget(),oldClear=renderer.autoClear,oldBG=scene.background,oldOverride=scene.overrideMaterial,oldShadow=renderer.shadowMap.autoUpdate,oldActor=model.visible,oldChildren=scene.children.map(o=>[o,o.visible]),materials=new Map();
   const oldColor=renderer.getClearColor(new T.Color()),oldAlpha=renderer.getClearAlpha();
   try{
    renderer.setRenderTarget(target);renderer.autoClear=false;renderer.setClearColor(black,1);scene.background=null;renderer.shadowMap.autoUpdate=false;
    scene.overrideMaterial=null;model.visible=false;
    scene.traverse(o=>{if(o.isMesh||o.isPoints||o.isLine){for(const m of Array.isArray(o.material)?o.material:[o.material])if(m&&!materials.has(m)){materials.set(m,m.colorWrite);m.colorWrite=false;}}});
    renderer.clear(true,true,true);renderer.render(scene,camera);
    for(const [m,state] of materials)m.colorWrite=state;
    for(const o of scene.children)o.visible=o===model;model.visible=true;scene.overrideMaterial=white;
    renderer.render(scene,camera);const visible=count();
    renderer.clear(true,true,true);renderer.render(scene,camera);const total=count();
    if(total<35||visible>total+3)throw Error('Actor silhouette outside valid camera: '+JSON.stringify({visible,total}));
    return {visiblePixels:visible,actorPixels:total,ratio:Math.min(1,visible/total)};
   } finally{
    for(const [m,state] of materials)m.colorWrite=state;
    for(const [o,state] of oldChildren)o.visible=state;
    model.visible=oldActor;scene.background=oldBG;scene.overrideMaterial=oldOverride;renderer.shadowMap.autoUpdate=oldShadow;renderer.autoClear=oldClear;renderer.setClearColor(oldColor,oldAlpha);renderer.setRenderTarget(oldTarget);
   }
  },
  dispose(){target.dispose();white.dispose();}
 }
}
