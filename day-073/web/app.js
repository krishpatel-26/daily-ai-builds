import {$} from './io.js';
import {setupKit} from './kit.js';
import {setupLots} from './lots.js';

function switchTab(tab) {
  for(const key of ['kit','lot']) {
    $(key).hidden=key!==tab;
    $(key+'Tab').setAttribute('aria-pressed',String(key===tab));
  }
  window.scrollTo(0,0);
}
$('kitTab').onclick=()=>switchTab('kit');
$('lotTab').onclick=()=>switchTab('lot');
const chooseExample=setupLots();
setupKit(lot=>{if(chooseExample(lot)) switchTab('lot');});
