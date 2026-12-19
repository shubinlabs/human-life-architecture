import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),dir=path.join(root,'content/books/01-philosophy/part-01/chapter-01');
const read=p=>fs.readFileSync(path.join(root,p),'utf8'),assert=(v,m)=>{if(!v)throw new Error(m)};
const manifest=JSON.parse(fs.readFileSync(path.join(dir,'article-01-02.versions.json'),'utf8'));
const current=fs.readFileSync(path.join(dir,'01-02-scientific-and-philosophical-knowledge.md'),'utf8'),archive=fs.readFileSync(path.join(dir,'versions/0.2.0.md'),'utf8');
const currentModule=read('src/data/article-01-02.js'),archiveModule=read('src/data/article-01-02-v0-2.js'),renderer=read('src/ui/renderers.js'),app=read('src/app.js'),progress=read('src/ui/reading-progress.js');
assert(manifest.article_id==='HLA-01-01-02'&&manifest.latest_version==='0.3.0','Article identity/version mismatch');
assert(manifest.published_version===null&&manifest.reader_default_version==='0.3.0'&&manifest.preview_mode,'Preview state mismatch');
assert(manifest.versions.some(v=>v.version==='0.2.0'&&v.status==='archived-experimental'),'Archive manifest missing');
assert(manifest.versions.some(v=>v.version==='0.3.0'&&v.status==='editorial-draft'&&v.date===null),'Draft manifest invalid');
assert(current.includes('version: 0.3.0')&&archive.includes('version: 0.2.0'),'Markdown version metadata missing');
assert(current.includes('[@author:vygotsky|')&&current.includes('[@author:leontiev|'),'Stable author refs missing');
function extract(s,n){const a=s.indexOf('export const '+n+' = ')+('export const '+n+' = ').length,b=s.lastIndexOf(';');assert(a>0&&b>a,'Cannot parse '+n);return JSON.parse(s.slice(a,b).trim())}
function slug(h){return h.replace(/^\d+\.\s*/,'').toLocaleLowerCase('ru').replace(/[^\p{L}\p{N}\s-]/gu,'').trim().replace(/\s+/g,'-')}
function mids(s){return [...s.matchAll(/^#{2,3}\s+(.+)$/gm)].map(m=>slug(m[1]))}
function hids(s){return [...s.matchAll(/<h[2-3]\b[^>]*id="([^"]+)"/g)].map(m=>m[1])}
assert(JSON.stringify(mids(current))===JSON.stringify(hids(extract(currentModule,'article02Html'))),'Current Markdown/HTML anchors differ');
assert(JSON.stringify(mids(archive))===JSON.stringify(hids(extract(archiveModule,'article02HtmlV020'))),'Archive Markdown/HTML anchors differ');
assert(renderer.includes('data-article-version-select')&&renderer.includes('article02HtmlV020'),'Version selector missing');
assert(app.includes('changeArticleVersion(version)')&&app.includes("searchParams.set('version'"),'URL version routing missing');
assert(progress.includes('articleRecordKey')&&progress.includes('01-02@0.2.0'),'Version-scoped progress missing');
console.log('Article 1.2 version validation passed.');
