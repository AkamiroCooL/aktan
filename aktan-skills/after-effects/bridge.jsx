(function(op,a,tag){
var p=app.project, group=false, result="", i, item, comp, layer;
function shortName(s){return String(s).replace(/[\r\n]/g," ").slice(0,24);}
function run(){
 if(op==="project_info"){
  var out="After Effects "+app.version+", items: "+p.numItems, count=0;
  for(i=1;i<=p.numItems && count<20;i++){
   item=p.item(i);
   if(item instanceof CompItem){out+="\n"+item.id+" "+shortName(item.name);count++;}
  }
  return out;
 }
 if(op==="import_video"){
  var media=new File(a.path);
  if(!media.exists)throw Error("Missing media");
  for(i=1;i<=p.numItems;i++){
   item=p.item(i);
   if(item instanceof FootageItem && item.file && item.file.fsName===media.fsName)return "Footage ID "+item.id;
  }
  var opts=new ImportOptions(media);opts.sequence=false;
  if(!opts.canImportAs(ImportAsType.FOOTAGE))throw Error("Not footage");
  opts.importAs=ImportAsType.FOOTAGE;
  item=p.importFile(opts);
  return "Footage ID "+item.id;
 }
 if(op==="save_project"){
  var dst=new File(a.path);
  if(dst.exists || !dst.parent.exists)throw Error("Choose a new path in an existing folder");
  p.save(dst);
  if(!p.file || p.file.fsName!==dst.fsName || !dst.exists)throw Error("Save failed");
  return "Saved "+dst.fsName;
 }

 if(op!=="create_composition"){
  comp=p.itemByID(a.comp_id);
  if(!(comp instanceof CompItem))throw Error("Missing composition");
 }
 if(op==="composition_info"){
  var info=shortName(comp.name)+" "+comp.width+"x"+comp.height+" "+comp.frameRate+" fps "+comp.duration+" s, layers: "+comp.numLayers;
  for(i=1;i<=Math.min(25,comp.numLayers);i++)info+="\n"+i+" "+shortName(comp.layer(i).name);
  return info;
 }
 app.beginUndoGroup("AKTAN "+op);group=true;
 if(op==="create_composition"){
  comp=p.items.addComp(a.name,a.width,a.height,1,a.duration,a.fps);
  return "Composition ID "+comp.id;
 }
 if(op==="place_clip"){
  var f=p.itemByID(a.footage_id),start=a.start,end=start+a.duration;
  if(!(f instanceof FootageItem) || !f.hasVideo || end>comp.duration+.0001 ||
     a.offset+(a.freeze?comp.frameDuration:a.duration)>f.duration+.0001)throw Error("Check footage and trim range");
  layer=comp.layers.add(f);layer.startTime=start-a.offset;
  layer.inPoint=start;layer.outPoint=end;
  if(a.freeze){
   layer.audioEnabled=false;
   layer.timeRemapEnabled=true;
   var remap=layer.property("ADBE Time Remapping");
   remap.setValueAtKey(1,a.offset);remap.setValueAtKey(2,a.offset);
   layer.outPoint=end;
  } else if(layer.hasAudio){
   var gain=layer.property("ADBE Audio Group").property("ADBE Audio Levels");
   var fade=Math.min(.018,a.duration/4);
   gain.setValueAtTime(start,[-45,-45]);gain.setValueAtTime(start+fade,[0,0]);
   gain.setValueAtTime(end-fade,[0,0]);gain.setValueAtTime(end,[-45,-45]);
  }
  return "Placed layer "+layer.index;
 }
 if(op==="impact_fx"){
  layer=comp.layer(a.layer);
  var tr=layer.property("ADBE Transform Group"),sc=tr.property("ADBE Scale"),pos=tr.property("ADBE Position"),rot=tr.property("ADBE Rotate Z");
  if(layer.locked || layer.threeDLayer || layer.parent || pos.dimensionsSeparated || sc.isTimeVarying || pos.isTimeVarying || rot.isTimeVarying)throw Error("Use an unlocked 2D clip without animated transforms");
  var t=layer.inPoint,span=layer.outPoint-t,base=sc.value,center=pos.value;
  var beats=[[0,0,0,0],[.09,1,-.7,.35],[.18,-.8,.5,-.27],[.31,.44,-.45,.14],[.52,-.2,.12,-.06],[1,0,0,0]];
  for(i=0;i<beats.length;i++){
   var b=beats[i],at=t+b[0]*Math.min(span,.56),z=1+(a.zoom/100)*(i===0?.55:i===1?1:i===2?.85:i===3?.68:i===4?.46:.2);
   sc.setValueAtTime(at,[base[0]*z,base[1]*z]);
   pos.setValueAtTime(at,[center[0]+b[1]*a.shake,center[1]+b[2]*a.shake]);
   rot.setValueAtTime(at,rot.valueAtTime(t,true)+b[3]*a.shake/8);
  }
  if(a.blur>0){
   var blur=layer.property("ADBE Effect Parade").addProperty("ADBE Gaussian Blur 2");
   blur.property(1).setValueAtTime(t,a.blur);
   blur.property(1).setValueAtTime(t+Math.min(.1,span/2),0);
  }
  return "Impact keys "+sc.numKeys;
 }
 if(op==="add_text"){
  layer=comp.layers.addText(a.text);
  var src=layer.property("ADBE Text Properties").property("ADBE Text Document");
  var doc=src.value;doc.fontSize=a.font_size;doc.justification=ParagraphJustification.CENTER_JUSTIFY;src.setValue(doc);
  layer.property("ADBE Transform Group").property("ADBE Position").setValue([comp.width/2,comp.height/2]);
  return "Text layer "+layer.index;
 }
 if(op==="fade_in"){
  layer=comp.layer(a.layer);
  var opacity=layer.property("ADBE Transform Group").property("ADBE Opacity");
  if(layer.locked || !opacity || opacity.numKeys || opacity.expressionEnabled || layer.inPoint+a.seconds>layer.outPoint)throw Error("Check opacity, timing or lock");
  var value=opacity.value;
  opacity.setValueAtTime(layer.inPoint,0);opacity.setValueAtTime(layer.inPoint+a.seconds,value);
  return "Opacity keys: "+opacity.numKeys;
 }
 throw Error("Unsupported operation");
}
function assemble(cfg){
 if(p.numItems || p.file || p.dirty)throw Error("Expected a new blank project");
 var total=0,n,row,clock=0;
 for(n=0;n<cfg.clips.length;n++)total+=cfg.clips[n].duration;
 function step(action,params){
  op=action;a=params;
  try{return run();}catch(e){throw Error(action+" clip "+n+" "+e.toString()+" line "+e.line);}
  finally{if(group){app.endUndoGroup();group=false;}}
 }
 step("create_composition",{name:cfg.name,width:cfg.width,height:cfg.height,duration:total,fps:cfg.fps});
 var cid=comp.id;
 for(n=0;n<cfg.clips.length;n++){
  row=cfg.clips[n];
  var fid=parseInt(step("import_video",row).split(" ")[2],10);
  row.comp_id=cid;row.footage_id=fid;row.start=clock;row.layer=1;
  step("place_clip",row);
  if(row.zoom || row.shake || row.blur)step("impact_fx",row);
  clock+=row.duration;
 }
 var info=step("composition_info",{comp_id:cid});
 return step("save_project",cfg)+"\n"+info;
}

try{result=op==="assemble_edit"?assemble(a):run();}catch(e){result="ERROR "+e.toString();}finally{if(group)app.endUndoGroup();}
var panel=new Window("palette",tag+encodeURIComponent(result),undefined,{closeButton:false});
panel.add("statictext",undefined,"After Effects MCP");panel.opacity=0;panel.show();
for(var j=0;j<8;j++){panel.update();$.sleep(60);}
panel.close();
})
