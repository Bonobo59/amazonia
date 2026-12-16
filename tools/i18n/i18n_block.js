/* =========================================================
   LANGUE : FR (défaut) / EN — tout texte affiché passe par _L (dictionnaire FR → EN)
   ========================================================= */
const LANG = (()=>{ try{ const q=new URLSearchParams(location.search).get('lang'); if(q==='en'||q==='fr'){ localStorage.setItem('am_lang',q); return q; } return localStorage.getItem('am_lang')||'fr'; }catch(e){ return 'fr'; } })();
const I18N = /*DICT*/{};
const I18N_ST = /*STATIC*/{};
const I18N_ENV = new Set(Object.values(I18N));            // valeurs déjà anglaises : jamais retraduites
const I18N_REV = {}; for (const k in I18N) if (!k.includes('{}') && !(I18N[k] in I18N_REV)) I18N_REV[I18N[k]] = k;
// valeur insérée dans une phrase : noms de cartes, rôles, couleurs…
function trV(x){
  if (typeof x!=='string' || !x) return x;
  if (LANG==='en'){
    if (I18N_ENV.has(x)) return x;
    if (I18N[x]!==undefined) return I18N[x];
    let m;
    if ((m=x.match(/^(.+) \(vous\)$/))) return trV(m[1])+' (you)';
    if ((m=x.match(/^Exploitant (\d)$/))) return 'Exploiter '+m[1];
    if ((m=x.match(/^IA Exploitant( \d)?$/))) return 'AI Exploiter'+(m[1]||'');
    if ((m=x.match(/^Fresque (\d+)$/))) return 'Fresco '+m[1];
    return x;
  }
  if (I18N_REV[x]!==undefined && !(x in I18N)) return I18N_REV[x];
  let m;
  if ((m=x.match(/^(.+) \(you\)$/))) return trV(m[1])+' (vous)';
  if ((m=x.match(/^Exploiter (\d)$/))) return 'Exploitant '+m[1];
  return x;
}
function i18nFill(t, v){ let i=0; return t.replace(/\{(\d*)\}/g,(m,n)=>{ const x=v[n===''?i++:+n]; return String(trV(x===undefined?'':x)); }); }
function _L(s, ...v){
  if (typeof s==='string') return LANG==='en' && I18N[s]!==undefined ? I18N[s] : s;
  const key=s.join('{}'); let out;
  if (LANG==='en' && I18N[key]!==undefined) out=i18nFill(I18N[key], v);
  else { out=s[0]; for (let i=0;i<v.length;i++) out+=String(v[i])+s[i+1]; }
  _L.last={k:key, v, out}; return out;
}
// ligne du journal : réécrite dans la langue de celui qui lit (même en ligne)
function logT(l){
  if (!l||!l.k||!Array.isArray(l.v)) return l?l.t:'';
  if (LANG==='en') return I18N[l.k]!==undefined ? i18nFill(I18N[l.k], l.v) : l.t;
  return i18nFill(l.k, l.v);
}
const I18N_CARD_RX=/^img\/cards\/(at|pr|ct|en|ev|ob|obb|obbF|obbE|lx)\d+\.webp$/, I18N_BOARD_RX=/^img\/boards\/(central|central4|expl_\w+|foret)\.webp$/;
const CI = p => (LANG==='en' && typeof p==='string' && I18N_CARD_RX.test(p)) ? p.replace('img/cards/','img/cards/en/') : p;
const BI = p => (LANG==='en' && typeof p==='string' && I18N_BOARD_RX.test(p)) ? p.replace('img/boards/','img/boards/en/') : p;
const IMGX = p => BI(CI(p));
// filet de sécurité (EN) : textes et info-bulles du DOM égaux à une entrée du dictionnaire
const I18N_DOM = {}; for (const k in I18N) if (!k.includes('{}') && !I18N_ENV.has(k)) I18N_DOM[k]=I18N[k]; Object.assign(I18N_DOM, I18N_ST);
function i18nNode(root){
  if (LANG!=='en' || !root) return;
  const tw=document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n=root.nodeType===3?root:tw.nextNode(); n; n=tw.nextNode()){
    const v=n.nodeValue, t=v.trim(); if (!t || t.length>400) continue;
    let r=I18N_DOM[t]; if (r===undefined){ const q=trV(t); if (q!==t) r=q; } if (r!==undefined) n.nodeValue=v.replace(t, r);
  }
  if (root.querySelectorAll) for (const el of [root, ...root.querySelectorAll('[title],[placeholder],[data-tipx],[alt]')]){
    if (!el.getAttribute) continue;
    for (const a of ['title','placeholder','data-tipx','alt']){ const v=el.getAttribute(a); if (v && I18N_DOM[v.trim()]!==undefined) el.setAttribute(a, I18N_DOM[v.trim()]); }
  }
}
if (LANG==='en'){
  try{ document.documentElement.lang='en'; }catch(e){}
  const go=()=>{ i18nNode(document.body); new MutationObserver(ms=>{ for (const m of ms) for (const n of m.addedNodes) if (n.nodeType===1||n.nodeType===3) i18nNode(n); }).observe(document.body,{childList:true,subtree:true}); };
  if (document.body) go(); else document.addEventListener('DOMContentLoaded', go);
}
document.addEventListener('click', e=>{ const b=e.target.closest&&e.target.closest('[data-lang]'); if(!b) return; e.preventDefault(); e.stopPropagation();
  if (b.dataset.lang===LANG) return; try{ localStorage.setItem('am_lang', b.dataset.lang); }catch(_){} location.reload(); }, true);
document.addEventListener('DOMContentLoaded',()=>{}); (function(){ const mark=()=>document.querySelectorAll('[data-lang]').forEach(b=>b.classList.toggle('on', b.dataset.lang===LANG)); if(document.readyState!=='loading') setTimeout(mark,0); else document.addEventListener('DOMContentLoaded',mark); })();
