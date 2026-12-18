"""research: sourced period references -> film_spec/research/period_reference.json. Pure python.
   Every reference states source URL, date, geographic context, the object/design it informs, relevance, confidence and known uncertainty (spec 3.2).
   research.ref(...)  builds one entry;  research.write(refs, path);  research.coverage(refs, needs) -> needs with no reference (a hero object without a reference is a failure)."""
import json, os
def ref(source, title, date, context, obj, relevance, confidence, uncertainty='none known', kind='museum/archive'):
    assert source.startswith('http'), 'source must be a URL'; assert confidence in ('high', 'medium', 'low')
    return dict(source=source, title=title, date=date, context=context, object=obj, relevance=relevance, confidence=confidence, uncertainty=uncertainty, kind=kind)
def write(refs, path, extra=None):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(dict(references=refs, **(extra or {})), open(path, 'w'), indent=1); return path
def coverage(refs, needs):
    have = ' '.join((r['object'] + ' ' + r['title']).lower() for r in refs)
    return [n for n in needs if not any(w in have for w in n.lower().split()[:2])]
