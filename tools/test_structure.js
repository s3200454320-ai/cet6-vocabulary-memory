const fs = require('fs');
global.window = { VOCABULARY: [] };
global.localStorage = { getItem: () => null, setItem: () => {} };
global.document = {};
const app = fs.readFileSync(require('path').join(__dirname, '..', 'dist', 'app.js'), 'utf8');
eval(app.split('function filtered')[0]);
const vocabSource = fs.readFileSync(require('path').join(__dirname, '..', 'dist', 'vocabulary.js'), 'utf8');
const payload = vocabSource.replace(/^window\.VOCABULARY\s*=\s*/, '').replace(/;\s*$/, '');
const data = JSON.parse(payload);
for (const word of ['recess', 'trajectory', 'intern', 'dull', 'effectiveness']) {
  const item = data.find(x => x.word === word);
  console.log('\n' + word, JSON.stringify(structureDetail(item.detail), null, 2));
}
