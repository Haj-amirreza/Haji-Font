"""Turn the GitHub Pages site and font kit into one offline HTML file."""
from pathlib import Path
from base64 import b64encode
from zipfile import ZipFile
import json
import re
import struct

root = Path('docs/studio')
page = Path('docs/index.html').read_text()
kit = (root/'Haji-All.zip').read_bytes()
entries = {}
with ZipFile(root/'Haji-All.zip') as z:
    assert not z.testzip()
    for m in z.infolist():
        assert m.compress_type==8
        start = m.header_offset+30+sum(struct.unpack_from('<HH',kit,m.header_offset+26))
        entries[m.filename]=[start,start+m.compress_size]
logo = 'data:image/svg+xml;base64,'+b64encode((root/'logo.svg').read_bytes()).decode()
page = page.replace('studio/logo.svg',logo).replace('href="./"','href="#studio"')
css = (root/'style.css').read_text()
# Remove static URLs. Offline fonts are installed before the first render.
css = re.sub(r'^@font-face[^\n]+','',css,flags=re.M)
page = page.replace('<link rel="stylesheet" href="studio/style.css">','<style>'+css+'</style>')
page = page.replace('href="studio/Haji-All.zip" download','href="#" download="Haji-All.zip"')
page = page.replace('href="studio/fonts/README.txt"','id="notices" download="README.txt"')
page = page.replace('href="studio/fonts/manifest.json"','id="inputs" download="manifest.json"')
page = re.sub(r'<script src="studio/([^"]+)"></script>',lambda m:'<script>\n'+(root/m[1]).read_text()+'\n</script>',page)
page = page.replace("function source(f,w){return 'studio/'+","function source(f,w){return localFiles[")
page = page.replace("+f.files[w]}","+f.files[w]]}")
page = page.replace("$('ttf').href=source(family,weight)","$('ttf').href=source(family,weight);$('ttf').download=family.files[weight]")
start = """
const localFiles={}
async function boot(){
 const payload=Uint8Array.from(atob('ZIP64'),c=>c.charCodeAt(0))
 const archive=new Blob([payload],{type:'application/zip'})
 document.querySelector('.download').href=URL.createObjectURL(archive)
 const offsets=OFFSETS
 await Promise.all(Object.entries(offsets).map(async ([name,[a,b]])=>{
   const stream=archive.slice(a,b).stream().pipeThrough(new DecompressionStream('deflate-raw'))
   const data=await new Response(stream).arrayBuffer()
   localFiles[name]=URL.createObjectURL(new Blob([data],{type:name.endsWith('.ttf')?'font/ttf':'application/octet-stream'}))
 }))
 $('notices').href=localFiles['fonts/README.txt']
 $('inputs').href=localFiles['fonts/manifest.json']
 for(const [name,key,weight] of [['ui','KadrUI-Regular','400'],['ui','KadrUI-Bold','600 950'],['brand','ZarbDisplay-Black','400']]){
  const f=new FontFace(name,'url('+localFiles['fonts/Haji'+key+'.ttf']+')',{weight})
  document.fonts.add(await f.load())
 }
 init()
}
boot().catch(e=>{console.error(e);toast('برای باز کردن نسخهٔ آفلاین از مرورگر به‌روز کروم، فایرفاکس یا سافاری استفاده کن.',60000)})
"""
assert page.count('\ninit()\n')==1
page=page.replace('\ninit()\n',start.replace('OFFSETS',json.dumps(entries)).replace('ZIP64',b64encode(kit).decode()))
dest=Path('build/Haji-Font.html')
dest.parent.mkdir(exist_ok=True)
dest.write_text(page)
print(dest,dest.stat().st_size)
