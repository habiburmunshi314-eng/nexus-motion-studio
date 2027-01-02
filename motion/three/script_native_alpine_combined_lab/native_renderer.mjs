/** Dormant reusable native combined representative renderer. It has no route
 * planner and consumes an already verified world/cast/actual skin gate.
 * No full video API; explicit maximum ten representative frames. */
const req=(ok,m)=>{if(!ok)throw Error(m)};
const ticks=[0,12,24,36,48,59,60,72,96,119];
export async function prepareVerifiedCombinedNative({T,world,terrain,tracking,poseAt,forest,combined,attachMaterial,textures,statistics,assetReceipt,optIn=false}){
 req(optIn&&T.REVISION==='187'&&combined.renderAuthorized===false&&combined.rasterCount===0&&combined.failures.length===0&&['actual_combined_skin_geometry_pass_environment_hold','actual_combined_skin_geometry_pass_quality_review_required'].includes(combined.status),'Combined geometry HOLD');
 req(tracking.renderAuthorized===false&&tracking.samples.length===121&&tracking.actorId===combined.actorId&&tracking.worldId===world.id&&combined.worldId===world.id&&forest.group?.isGroup&&forest.renderAuthorized===false,'Combined actor/world/camera mismatch');
 const needsAtlas=combined.environmentHolds.length===1&&combined.environmentHolds[0]==='HOLD native source depth atlas binding pending';
 req((needsAtlas&&typeof forest.bindNativeAtlas==='function'&&forest.cardConservativeSightlineClearance?.pass===true&&forest.cardConservativeSightlineClearance.minCardActorCameraGap>forest.cardConservativeSightlineClearance.maxEyeToActorBoundsDistance+.25&&Number.isInteger(forest.expectedNativeCards)&&forest.expectedNativeCards>0)||(!combined.environmentHolds.length&&!needsAtlas),'Combined structural environment HOLD');
 const geometryBefore=terrain.meshes.map(m=>m.geometry),material=attachMaterial(T,{world,terrain,textures,statistics,receipt:assetReceipt,mode:'script-world-no-trail-material-lab-preview'});
 req(terrain.meshes.every((m,i)=>m.geometry===geometryBefore[i]),'Material changed exact terrain geometry');
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setPixelRatio(1);renderer.setSize(1080,1920,false);renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
 const gl=renderer.getContext();req(gl.getError()===0,'Pre-atlas GL state error');let atlasProof=null;
 if(needsAtlas){const start=performance.now(),native=await forest.bindNativeAtlas(renderer);req(native?.group?.isGroup&&native.stats?.depthReconstruction&&native.stats.actualNativeCards===forest.expectedNativeCards&&native.stats.triangles===forest.expectedNativeCards*2&&gl.getError()===0,'Native source depth atlas HOLD');
 forest.group.add(native.group);forest.group.updateMatrixWorld(true);atlasProof={...native.stats,elapsedMs:performance.now()-start,glError:0};}
 renderer.setRenderTarget(null);renderer.setViewport(0,0,1080,1920);renderer.info.reset();
 const scene=new T.Scene();scene.background=new T.Color(0xc5d7e7);const fog=material.atmosphere?.fogExp2Density??.0011;req(Number.isFinite(fog)&&fog>=.0005&&fog<=.0015,'Unsupported atmosphere density');scene.fog=new T.FogExp2(0xc5d7e7,fog);
 const sun=new T.DirectionalLight(0xffe7bc,3.0);sun.position.set(-13,20,9);sun.target.position.set(0,0,2);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-16;sun.shadow.camera.right=16;sun.shadow.camera.top=16;sun.shadow.camera.bottom=-16;sun.shadow.camera.near=.5;sun.shadow.camera.far=60;sun.shadow.normalBias=.015;sun.shadow.bias=-.0001;
 const model=poseAt(0);model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;}});
 scene.add(sun,sun.target,new T.HemisphereLight(0xd5e7ff,0x74674a,2),...terrain.meshes,forest.group,model);
 const camera=new T.PerspectiveCamera(50,1080/1920,.05,6500);
 function setCamera(t){const q=tracking.samples[t];camera.position.set(...q.eye);camera.setFocalLength(q.focalMm);camera.quaternion.set(...q.quat);camera.updateMatrixWorld(true);camera.updateProjectionMatrix();}
 setCamera(0);await renderer.compileAsync(scene,camera);
 const programs=renderer.info.programs.map(q=>({linked:gl.getProgramParameter(q.program,gl.LINK_STATUS),log:gl.getProgramInfoLog(q.program)||'',vertexLog:gl.getShaderInfoLog(q.vertexShader)||'',fragmentLog:gl.getShaderInfoLog(q.fragmentShader)||''})),shaderProof={programs,glError:gl.getError(),renderCalls:renderer.info.render.calls,atlasProof,geometry:material.geometry,atmosphere:material.atmosphere||{fogExp2Density:fog},renderAuthorized:false};
 req(programs.length&&programs.every(q=>q.linked&&!q.log&&!q.vertexLog&&!q.fragmentLog)&&shaderProof.glError===0&&shaderProof.renderCalls===0,'Native combined shader link HOLD');
 const rendered=new Set();
 return {renderer,scene,camera,shaderProof,status:'actual_combined_native_shader_and_environment_pass_visual_review_required',renderAuthorized:false,rasterCount:0,
  renderDiagnostic(t){req(ticks.includes(t)&&!rendered.has(t)&&rendered.size<10,'Representative render budget invalid');req(poseAt(t)===model,'Actual model substitution');setCamera(t);renderer.render(scene,camera);const err=gl.getError();req(err===0,'Combined native raster GL error');rendered.add(t);return{tick:t,width:renderer.domElement.width,height:renderer.domElement.height,triangles:renderer.info.render.triangles,drawCalls:renderer.info.render.calls,glError:err,actorId:tracking.actorId,worldId:tracking.worldId,renderedCount:rendered.size};}
 };
}
