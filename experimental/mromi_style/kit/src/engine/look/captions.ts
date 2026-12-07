// ENGINE look/captions: the caption chunker. Ricks Clips captions are 1-2 words, lowercase, swapped hard on the word.
// A function word (a, the, of, to ...) never stands alone: it rides with the next word ("the lantern", "of the house").
// A chunk never runs over a sentence or phrase mark (. , ! ? ; :) or a pause longer than 0.25 s.
export const FUNC = new Set(['a', 'an', 'the', 'of', 'to', 'in', 'on', 'at', 'by', 'for', 'with', 'from', 'into', 'onto', 'and', 'or', 'but', 'nor',
  'his', 'her', 'its', 'their', 'my', 'your', 'our', 'this', 'that', 'these', 'those', 'as', 'than', 'is', 'was', 'are', 'were', 'be', 'so', 'if', 'no', 'not']);
const bare = (w: string) => w.toLowerCase().replace(/[^a-z0-9']/g, '');
/** words [text, start, end] -> caption chunks [first, last] (word indexes, inclusive) */
export function chunkCaps(words: [string, number, number][]): [number, number][] {
  const out: [number, number][] = [], n = words.length;
  const brk = (i: number) => i + 1 >= n || /[.,!?;:…]["”']?$/.test(words[i][0]) || words[i + 1][1] - words[i][2] > 0.25;
  const fw = (i: number) => FUNC.has(bare(words[i][0]));
  let i = 0;
  while (i < n) {
    let j = i;
    while (fw(j) && !brk(j) && j - i < 2) j++;          // function words ride with the next word (at most 3 words: "of the house")
    if (!fw(i) && !brk(j) && j + 1 < n && !fw(j + 1) && (bare(words[j][0]) + bare(words[j + 1][0])).length <= 12)
      j++;                                              // two short content words share a caption ("old man")
    out.push([i, j]); i = j + 1;
  }
  return out;
}
