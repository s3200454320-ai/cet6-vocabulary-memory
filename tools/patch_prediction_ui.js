const fs = require('fs');
const path = require('path');
const file = path.join(__dirname, '..', 'dist', 'app.js');
let source = fs.readFileSync(file, 'utf8');

const replacements = [
  [
    "state.mode==='synonyms'?'同义替换库':state.reviewOnly",
    "state.mode==='synonyms'?'同义替换库':state.mode==='predictions'?'考前预测专题':state.reviewOnly",
  ],
  [
    "if(state.mode==='synonyms')renderSynonyms();if(state.mode==='pdf')",
    "if(state.mode==='synonyms')renderSynonyms();if(state.mode==='predictions')renderPredictions();if(state.mode==='pdf')",
  ],
  [
    "$('#synonymSearch').oninput=renderSynonyms;",
    "$('#synonymSearch').oninput=renderSynonyms;$('#predictionSearch').oninput=renderPredictions;",
  ],
  [
    "initCategories();renderSynonyms();render();",
    "initCategories();renderSynonyms();renderPredictions();render();",
  ],
  [
    "$('#cardTags').innerHTML=(w.sources||[]).map(x=>`<span>${escapeHtml(x)}</span>`).join('');",
    "$('#cardTags').innerHTML=[...(w.sources||[]),...(predictionVocabulary.some(item=>item.term.toLowerCase()===w.word.toLowerCase())?['考前预测']:[])].map(x=>`<span>${escapeHtml(x)}</span>`).join('');",
  ],
  [
    "!['pdf','synonyms'].includes(state.mode)",
    "!['pdf','synonyms','predictions'].includes(state.mode)",
  ],
];

for (const [before, after] of replacements) {
  if (source.includes(after)) continue;
  if (!source.includes(before)) throw new Error(`Expected app.js fragment not found: ${before}`);
  source = source.split(before).join(after);
}

fs.writeFileSync(file, source, 'utf8');
