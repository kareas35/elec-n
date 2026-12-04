// Elektronik Akademi arsiv - eski Blogger icerigindeki bos satirlari sikistirir.
// 1) Metni ve gorseli olmayan bos blok elemanlarini (div/p/h2/h3/h4) kaldirir.
// 2) Ardisik satir sonlarini (<br>) tek satir sonuna indirir: metin veya gorsel
//    olmadan gelen her ek <br> silinir. Metin, link ve gorsel degismez.
(function () {
  const root = document.querySelector('.panel');
  if (!root) return;

  const KEEP = 'img,iframe,video,audio,object,embed,table,hr,a,input,select,textarea,button,pre,code,ul,ol,li';
  const BLOCKS = 'div,p,h2,h3,h4';

  function isBlank(el) {
    if (el.querySelector(KEEP)) return false;
    return el.textContent.replace(/ /g, ' ').trim() === '';
  }

  // 1) Bos blok elemanlari (ic ice olanlar icin sondan basa)
  const blocks = Array.from(root.querySelectorAll(BLOCKS)).reverse();
  for (const el of blocks) {
    if (el.isConnected && isBlank(el)) el.remove();
  }

  // 2) Belge sirasinda ilerle; ust uste gelen <br> etiketlerinin ikincisi ve sonrakiler silinir
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
  const extraBreaks = [];
  let afterBreak = false;
  let node;
  while ((node = walker.nextNode())) {
    if (node.nodeType === Node.TEXT_NODE) {
      if (node.textContent.replace(/ /g, ' ').trim() !== '') afterBreak = false;
      continue;
    }
    if (node.nodeName === 'BR') {
      if (afterBreak) extraBreaks.push(node);
      afterBreak = true;
      continue;
    }
    if (node.matches(KEEP)) afterBreak = false;
  }
  for (const br of extraBreaks) br.remove();
})();
