import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),dir=path.join(root,'content/books/01-philosophy/part-01/chapter-01');
const read=p=>fs.readFileSync(path.join(root,p),'utf8'),assert=(v,m)=>{if(!v)throw new Error(m)};
const manifest=JSON.parse(fs.readFileSync(path.join(dir,'article-01-02.versions.json'),'utf8'));
const current=fs.readFileSync(path.join(dir,'01-02-scientific-and-philosophical-knowledge.md'),'utf8'),archive=fs.readFileSync(path.join(dir,'versions/0.2.0.md'),'utf8'),archive040=fs.readFileSync(path.join(dir,'versions/0.4.0.md'),'utf8');
const currentModule=read('src/data/article-01-02.js'),archiveModule=read('src/data/article-01-02-v0-2.js'),archive030Module=read('src/data/article-01-02-v0-3.js'),renderer=read('src/ui/renderers.js'),app=read('src/app.js'),progress=read('src/ui/reading-progress.js');
assert(manifest.article_id==='HLA-01-01-02'&&manifest.latest_version==='0.5.0','Article identity/version mismatch');
assert(manifest.published_version==='0.5.0'&&manifest.reader_default_version==='0.5.0'&&!manifest.preview_mode,'Published state mismatch');
assert(manifest.versions.some(v=>v.version==='0.2.0'&&v.status==='archived-experimental'),'Archive manifest missing');
assert(manifest.versions.some(v=>v.version==='0.3.0'&&v.status==='archived-editorial-draft'&&v.path==='versions/0.3.0.md'),'Version 0.3.0 archive missing');
assert(manifest.versions.some(v=>v.version==='0.4.0'&&v.status==='archived-editorial-draft'&&v.path==='versions/0.4.0.md'),'Version 0.4.0 archive missing');
assert(manifest.versions.some(v=>v.version==='0.5.0'&&v.status==='published'&&v.date==='2026-12-22'&&v.permalink),'Published version manifest invalid');
assert(current.includes('version: 0.5.0')&&current.includes('status: published')&&archive.includes('version: 0.2.0')&&archive040.includes('version: 0.4.0'),'Markdown version metadata missing');
assert(current.includes('  - vygotsky')&&current.includes('  - darwin'),'Stable author references missing from article metadata');
function extract(s,n){const marker='export const '+n+' = ',a=s.indexOf(marker)+marker.length,b=s.lastIndexOf(';');assert(a>0&&b>a,'Cannot parse '+n);const raw=s.slice(a,b).trim();if(raw.startsWith('String.raw`'))return raw.slice(10,raw.lastIndexOf('`'));return JSON.parse(raw)}
function slug(h){return h.replace(/^\d+\.\s*/,'').toLocaleLowerCase('ru').replace(/[^\p{L}\p{N}\s-]/gu,'').trim().replace(/\s+/g,'-')}
function markdownH2(s){return [...s.matchAll(/^##\s+(.+)$/gm)].map(m=>slug(m[1]))}
function htmlH2(s){return [...s.matchAll(/<h2\b[^>]*id="([^"]+)"/g)].map(m=>m[1])}
const currentHtml=extract(currentModule,'article02Html'),archiveHtml=extract(archiveModule,'article02HtmlV020'),archive030Html=extract(archive030Module,'article02HtmlV030');
assert(JSON.stringify(markdownH2(archive040))===JSON.stringify(htmlH2(currentHtml)),'Version 0.4.0 Markdown/HTML anchors differ');
assert(JSON.stringify(markdownH2(fs.readFileSync(path.join(dir,'versions/0.3.0.md'),'utf8')))===JSON.stringify(htmlH2(archive030Html)),'Version 0.3.0 Markdown/HTML anchors differ');
const oldIds=htmlH2(archiveHtml);
assert(['introduction','conclusion','sources','психология-психика-поведение-и-развитие'].every(id=>oldIds.includes(id)),'Archive HTML anchors missing');
assert(currentHtml.includes('потерял работу')&&currentHtml.includes('class="author-link"') && currentHtml.includes('data-not-used')===false,'Current HTML projection missing rewritten content');
assert(renderer.includes('data-article-version-select')&&renderer.includes('article02HtmlV020')&&renderer.includes('article02HtmlV030')&&renderer.includes('article02HtmlV050'),'Version selector missing article projections');
assert(renderer.includes('setArticle02HtmlV050')&&renderer.includes('Опубликованная редакция 0.5.0'),'Published version renderer missing');
assert(app.includes("'0.5.0'")&&app.includes("DEFAULT_ARTICLE_02_VERSION = '0.5.0'")&&app.includes('window.marked.parse'),'Version 0.5.0 loading/routing is not enabled');
assert(app.includes('changeArticleVersion(version)')&&app.includes("searchParams.set('version'"),'URL version routing missing');
assert(progress.includes('articleRecordKey')&&progress.includes('01-02@0.2.0'),'Version-scoped progress missing');
console.log('Article 1.2 version validation passed.');
