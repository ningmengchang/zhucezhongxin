const fs=require("fs"),Ajv=require('ajv/dist/2020'),addFormats=require('ajv-formats')
const [models,inputs]=JSON.parse(fs.readFileSync('ajv_inputs.json'))
const ajvs={}
for (const v of [1,2]) {
 const a=new Ajv({strict:false,validateFormats:true,allErrors:true})
 addFormats(a,{mode:'full'})
 for (const [name,m] of Object.entries(models[v])) a.addSchema(m,name)
 ajvs[v]=a
}
const rows=JSON.parse(fs.readFileSync('cases_py.json'))
let alln=0,pass=0
for (const [v,g,b,n,data] of inputs){
 let rule=ajvs[v].getSchema(b+'-'+g)
 let ok=rule(data),err=rule.errors || []
 if (typeof n==='string') {
  alln++;if (ok)pass++
  else console.warn('official',v,g,b,n,err[0])
 }else{
  let x=rows[n-1][4].find(t=>t[0]==v)
  if (ok!==x[1]) console.log('difference',n,v,rows[n-1][2],x[1],ok)
  x[1]=ok;x[3]=err.map(y=>[y.instancePath,y.keyword,y.message])
 }
}
console.log('ajv',require('ajv/package.json').version,require('ajv-formats/package.json').version,pass,alln)
fs.writeFileSync('cases.json',JSON.stringify(rows))
