// Extrait les chaînes françaises du script principal d'index.html (positions + texte)
const fs = require('fs'); const acorn = require('acorn'); const walk = require('acorn-walk');
const html = fs.readFileSync(process.argv[2], 'utf8');
const start = html.indexOf('<script>', html.indexOf('firebase-database-compat.js')) + 8;
const end = html.indexOf('</script>', start);
const src = html.slice(start, end);
const ast = acorn.parse(src, { ecmaVersion: 2022, ranges: true });
const FR = /[àâäéèêëîïôöùûüçÀÂÉÈÊÎÔÙÛÇ’«»œ]|\b(le|la|les|des|du|de|une|un|est|pour|avec|sur|dans|vos|votre|vous|Cliquez|Passer|Annuler|Terminer|Aucun|Aucune|tour|manche|carte|cartes|jeton|jetons|zone|zones|Peuple|Peuples|Forêt|Exploitant|Exploitants|Protecteur|Rivière|Enquête|Atout|Atouts|Contrat|Contrats|Projet|Projets|Objectif|Objectifs|Partie|partie|Joueur|joueur|Jouer|Retour|Valider|Choisissez|Piocher|Placer|Prestige|Conscience|Fresque|Arène|Arènes|Alignement|Rien|Oui|Non|et|ou|puis|pas|plus|son|sa|ses|leur|aux|au|en)\b/;
const out = [];
const parentOf = new Map();
walk.fullAncestor(ast, (node, ancestors) => {
  if (node.type !== 'Literal' && node.type !== 'TemplateLiteral') return;
  if (node.type === 'Literal' && typeof node.value !== 'string') return;
  const par = ancestors[ancestors.length - 2];
  if (par && par.type === 'Property' && par.key === node && !par.computed) return; // clé d'objet
  if (par && par.type === 'TaggedTemplateExpression') return;
  if (par && par.type === 'CallExpression' && par.callee && par.callee.name === '_L') return;
  if (par && par.type === 'MemberExpression' && par.property === node) return;
  let text;
  if (node.type === 'Literal') text = node.value;
  else text = node.quasis.map(q => q.value.cooked).join('{}');
  const plain = text.replace(/<[^>]*>/g, m => ' ' + (m.match(/(?:title|placeholder|data-tipx|alt)="[^"]*"/g) || []).join(' ') + ' ').replace(/\$\{[^}]*\}/g, ' ');
  const ALL = process.argv[4] === 'all';
  if (!ALL && !/[A-Za-zÀ-ÿ]{2}/.test(plain)) return;
  const fr = /[A-Za-zÀ-ÿ]{2}/.test(plain) && FR.test(plain);
  if (!ALL && !fr) return;
  const gp = ancestors[ancestors.length - 3];
  let role = 'tag';
  if (par && ((par.type === 'BinaryExpression' && ['===','!==','==','!='].includes(par.operator)) || par.type === 'SwitchCase')) role = 'cmp';
  if (par && par.type === 'ArrayExpression' && gp && (gp.type === 'VariableDeclarator' || gp.type === 'ArrayExpression')) role = 'data';
  if (par && par.type === 'Property' && par.value === node && gp && gp.type === 'ObjectExpression') {
    const ggp = ancestors[ancestors.length - 4]; if (ggp && ggp.type === 'VariableDeclarator') role = 'dataobj';
  }
  if (par && par.type === 'CallExpression' && par.callee && par.callee.type === 'MemberExpression' && ['includes','startsWith','indexOf','test'].includes(par.callee.property.name)) role = 'cmp';
  out.push({ s: node.start + start, e: node.end + start, type: node.type, text, par: par ? par.type : '', role, fr });
});
// enlève les littéraux imbriqués dans un autre littéral retenu ? non : les templates imbriqués sont traités séparément
out.sort((a, b) => a.s - b.s);
fs.writeFileSync(process.argv[3], JSON.stringify(out, null, 0));
console.log(out.length, 'chaînes', out.filter(o => o.type === 'TemplateLiteral').length, 'templates');
