const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync(require('node:path').join(__dirname,'..','app.js'),'utf8');
test('series lightbox captions follow sequence order without mutating shared metadata',()=>{
 const declaration=source.split('\n').find(line=>line.startsWith('const seriesPhotos ='));
 const seriesPhotos=vm.runInNewContext(declaration+'\nseriesPhotos;');
 const original=[{id:'two',title:'Canonical two',description:'Original two',src:'two.jpg'}, {id:'one',title:'Canonical one',description:'Original one',src:'one.jpg'}];
 const notes={one:{title:'First',caption:'Editorial one'},two:{title:'Second',caption:'Editorial two'}};
 const result=seriesPhotos(original,{notes});
 assert.deepEqual(Array.from(result,p=>p.id),['two','one']);
 assert.equal(result[0].title,'Second');
 assert.equal(result[0].description,'Editorial two');
 assert.equal(result[0].src,'two.jpg');
 assert.notEqual(result[0],original[0]);
 assert.equal(original[0].title,'Canonical two');
 assert.equal(original[0].description,'Original two');
});
test('directory lists nonfeatured subject galleries independently of home selection',()=>{
 const directory={dataset:{directory:'true'},children:[],replaceChildren(){this.children=[];},append(child){this.children.push(child);}};
 const series={children:[],replaceChildren(){this.children=[];},append(child){this.children.push(child);}};
 const status={hidden:false};
 const context={allGalleries:[{title:'Museums',category:'Museums',page:'museums.html',featured:false,listed:true},{title:'Hidden',category:'Hidden',listed:false},{title:'Study',category:'Study',page:'study.html',series:{},listed:true}],featuredGalleries:[],catalogPhotos:[{id:'cover',category:'Museums'}],document:{createElement:()=>({setAttribute(){}})},$:selector=>({'#journal-stories':directory,'#series-stories':series,'#photography-status':status}[selector]),esc:String,thumbnailAttrs:()=>'',photoAlt:()=>''};
 const declaration=source.slice(source.indexOf('function renderStories(){'),source.indexOf('const seriesPhotos ='));
 vm.runInNewContext(declaration+'\nrenderStories();',context);
 assert.equal(directory.children.length,1);
 assert.equal(directory.children[0].href,'museums.html');
 assert.equal(series.children.length,1);
 assert.equal(series.children[0].href,'study.html');
 assert.equal(status.hidden,true);
});
test('justified rows preserve order, fit mixed orientations, and cap incomplete rows',()=>{
 const declaration=source.slice(source.indexOf('function justifiedRows('),source.indexOf('function justifySeries('));
 const layout=vm.runInNewContext(declaration+'\njustifiedRows;');
 for(const width of [620,960,1488]){
  for(const ratios of [[1.5,1.5,1.5,1.5],[1.5,1.5,1.5,1.5,2/3,1.5],[1.5,1.5,1.5,1.5,1.5,1.5,2/3]]){
   const target=Math.min(340,width/3.8),rows=layout(ratios,width,target,26);let next=0;
   for(const row of rows){
    assert.equal(row.start,next);next=row.end;
    assert.ok(row.height>0);
    const used=ratios.slice(row.start,row.end).reduce((sum,r)=>sum+r*row.height,0)+(row.end-row.start-1)*26;
    assert.ok(used<=width+.01);
    if(row.end<ratios.length)assert.ok(Math.abs(used-width)<.01);
    else assert.ok(row.height<=target);
   }
   assert.equal(next,ratios.length);
  }
 }
 const single=layout([2/3],1488,340,26);
 assert.equal(single[0].height,340);
});
