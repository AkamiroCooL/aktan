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
try{result=run();}catch(e){result="ERROR "+e.toString();}finally{if(group)app.endUndoGroup();}
var panel=new Window("palette",tag+encodeURIComponent(result),undefined,{closeButton:false});
panel.add("statictext",undefined,"After Effects MCP");panel.opacity=0;panel.show();
for(var j=0;j<8;j++){panel.update();$.sleep(60);}
panel.close();
})
