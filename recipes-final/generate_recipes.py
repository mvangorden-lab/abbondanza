
import json, re
from pathlib import Path

SRC = Path('/home/marcus/.openclaw/workspace/projects/abbondanza/ocr/collated-recipes.json')
OUTDIR = Path('/home/marcus/.openclaw/workspace/projects/abbondanza/recipes-final')
OUTDIR.mkdir(parents=True, exist_ok=True)
recipes = json.loads(SRC.read_text())

ITALIAN_MAP = {
    'uova':'eggs','uovo':'egg','rossi d\'uova':'egg yolks','rosso di tre uova':'yolks of 3 eggs','bianco':'white','bianchi':'egg whites',
    'burro':'butter','zucchero':'sugar','farina':'flour','lievito':'baking powder or yeast','olio':'oil','latte':'milk',
    'acqua':'water','sale':'salt','vaniglia':'vanilla','vanillla':'vanilla','limone':'lemon','limone tagliata a pezzetti':'chopped lemon',
    'noce tritata':'chopped walnuts','noci macinati':'ground walnuts','mandorle macinati':'ground almonds','mandorli blanched':'blanched almonds',
    'arancio':'orange','mandarino':'tangerine','caffè':'coffee','té':'tea','vermout':'vermouth','vermut':'vermouth',
    'ricotta':'ricotta','riso':'rice','crisco squagliato':'melted Crisco','squagliato':'melted','squagliado':'melted',
    'zucchero a velo':'confectioners\' sugar','carta oliata':'oiled paper','frigorifero':'refrigerator','forno':'oven',
    'mezza ora':'30 minutes','un\'ora':'1 hour','una ora':'1 hour','mezza tazza':'1/2 cup','un pizzico':'a pinch',
    'bicchierino':'small glass','cucchiaino':'teaspoon','cucchiai':'tablespoons','cucchiaio':'tablespoon','tazza':'cup','tazze':'cups',
    'pasta per dentro':'filling','pasta di dentro':'filling','mettere':'put','mischiare':'mix','mescolare':'mix','sbattere':'beat',
    'friggere':'fry','friggono':'fry','crescere':'rise','impastare':'knead','pallina':'ball','mezza luna':'half-moon',
    'si mette':'put','si mettono':'put','si prende':'take','si fa':'shape','si fanno':'shape','si stende':'flatten',
    'tritato':'crumbled','tritata':'chopped','pezzetti':'small pieces','qualunque':'any kind','pieno':'filled','dolci':'sweet',
    'questa':'this','ricetta':'recipe','buone':'good','buona':'good','assai':'very','poco':'a little','più':'more',
}

TITLE_TRANSLATIONS = {
    'sgute':'Sgute Easter Cookies', 'sguite':'Sgute Easter Cookies', 'l\'gule':'Sgute Easter Cookies',
    'crispelle':'Crispelle', 'crespelle':'Crispelle', 'zeppoli alla siciliana':'Sicilian Raisin Puffs',
    'pasticciotta':'Little Custard Tart', 'fialone':'Ricotta Easter Pie', 'torrone':'Honey Almond Candy',
    'zuppa inglese':'Italian Trifle', 'spianata':'Easter Bread', 'taralle':'Taralli', 'taralles cookies':'Taralli Cookies',
    'panettone':'Panettone', 'arancini di riso':'Rice Arancini', 'farfalette dolci':'Sweet Bow Knots',
    'pizza piena':'Stuffed Pizza Bread', 'cannoli':'Cannoli', 'amaretti':'Amaretti Cookies', 'san martini':'St. Martin Cookies',
}

CATEGORY_KEYWORDS = {
    'cookies':'cookies','cookie':'cookies','taralle':'cookies','biscott':'cookies','amaretti':'cookies','sgute':'cookies','snow ball':'cookies',
    'cake':'cakes','chiffon':'cakes','cheese cake':'cakes','cheesecake':'cakes','pound cake':'cakes','banana bread':'breads',
    'bread':'breads','spianata':'breads','panettone':'breads','rolls':'breads','loaf':'breads',
    'pie':'pies','tart':'pies','pastry':'pastries','pasticciotta':'pastries','cannoli':'pastries','cream puffs':'pastries','bow knots':'pastries',
    'pizza':'savory','arancini':'savory','rice pudding':'other','raisin puffs':'pastries','zuppa inglese':'other'
}

def clean_text(s):
    if not s:
        return ''
    s = s.replace('\r','')
    s = re.sub(r'~~(.*?)~~', r'\1', s)
    s = s.replace('°°', '°')
    s = re.sub(r'\s+',' ', s.replace('\n', ' \n ')).replace(' \n ', '\n')
    return s.strip()


def simple_translate(text):
    if not text:
        return ''
    out = text
    for k,v in sorted(ITALIAN_MAP.items(), key=lambda kv: -len(kv[0])):
        out = re.sub(rf'(?i)\b{re.escape(k)}\b', v, out)
    out = out.replace('Pinapple', 'Pineapple')
    out = out.replace('sguagliato', 'melted')
    out = out.replace('squaghato', 'melted')
    return out


def infer_title(recipe):
    title = (recipe.get('title') or '').strip()
    text = recipe.get('full_original_text','')
    if title.lower() == 'untitled' or not title:
        first = next((ln.strip() for ln in text.splitlines() if ln.strip()), recipe['recipe_id'])
        low = first.lower()
        if first and (low.startswith('continu') or low.startswith('drop in batter') or low.startswith('nella latte') or low.startswith('se si vogliono') or low.startswith('mettere') or low.startswith('fold ') or low.startswith('page two')):
            for cand in text.splitlines():
                cand = cand.strip()
                if not cand:
                    continue
                cl = cand.lower()
                if len(cand) < 3:
                    continue
                if any(cl.startswith(x) for x in ['continu', 'drop ', 'add ', 'mix ', 'put ', 'bake ', 'cook ', 'mettere ', 'si ', 'page ', 'fare ', 'fold ', 'grease ', 'preheat ', 'heat ']):
                    continue
                if any(w in cl for w in ['cookie','cake','bread','pie','cannoli','pasticciotta','crispelle','crespelle','sgute','pineapple','ricotta','zuppa inglese','panettone','taralle','arancini','cream puffs','banana']):
                    first = cand
                    break
        title = first[:80]
    return title


def english_title(title):
    t = title.strip()
    low = t.lower()
    for k,v in TITLE_TRANSLATIONS.items():
        if k in low:
            return v
    translated = simple_translate(t)
    return translated if translated != t else t


def category_for(title, text):
    blob = (title + ' ' + text).lower()
    for k,v in CATEGORY_KEYWORDS.items():
        if k in blob:
            return v
    return 'other'


def extract_yield(text):
    m = re.search(r'(?i)(makes|yield[s]?|ingredient for)\s+([^\n.;]+)', text)
    if m:
        return m.group(2).strip()
    m = re.search(r'(?i)(\d+\s*(?:dozen|dozens|rolls|loafs?|loaves|cannoli|cups?|pieces))', text)
    return m.group(1) if m else ''


def extract_times(text):
    prep = []
    cook = []
    for m in re.finditer(r'(?i)(\d+\s*(?:to\s*\d+\s*)?(?:minutes?|minute|hours?|hour|hrs?))', text):
        val = m.group(1)
        window = text[max(0,m.start()-35):min(len(text),m.end()+35)].lower()
        if any(w in window for w in ['bake','oven','cook','forno','fry','frigg']):
            cook.append(val)
        else:
            prep.append(val)
    return (prep[0] if prep else ''), (cook[0] if cook else '')


def parse_lines(text):
    return [ln.strip(' -\t') for ln in text.splitlines() if ln.strip() and 'PAGE BREAK' not in ln]


def build_ingredients(lines):
    ing=[]
    for ln in lines:
        low=ln.lower()
        if len(ing) >= 18:
            break
        if re.match(r'^(in |mix|beat|add|put|bake|cover|allow|heat|drop|cook|roll|wrap|fry|grease|preheat|turn|pour|place|divide|cut|shape|mettere|mischiare|mescolare|sbattere|si |fare|friggere)', low):
            continue
        if any(ch.isdigit() for ch in ln) or any(w in low for w in ['cup','cups','teasp','teaspoon','tablesp','tablespoon','lb','pkg','stick','egg','uova','tazza','tazze','cucchiai','cucchiaino','busta','flour','sugar','butter','cream','ricotta','raisins','oil','milk','vanilla','salt','baking','pineapple','walnut','almond']):
            item = simple_translate(ln)
            item = re.sub(r'\s+', ' ', item).strip(' .;')
            ing.append(item)
    # dedupe preserve order
    out=[]; seen=set()
    for x in ing:
        key=x.lower()
        if key not in seen:
            seen.add(key); out.append(x)
    return out[:15]


def build_instructions(lines):
    instr=[]
    buf=[]
    verbs=('mix','beat','add','put','bake','cover','allow','heat','drop','cook','roll','wrap','fry','grease','preheat','turn','pour','place','divide','cut','shape','dissolve','blend','knead','let','press','brush','spread','fold','cool','refrigerate','mettere','mischiare','mescolare','sbattere','friggere','lasciare','stendere','allargare','cuocere','fare','mettono','mettere')
    for ln in lines:
        low=ln.lower()
        if any(low.startswith(v) for v in verbs) or low.startswith('si '):
            buf.append(simple_translate(ln))
            if len(' '.join(buf)) > 90:
                instr.append(' '.join(buf))
                buf=[]
        elif instr and len(ln) < 80:
            instr[-1] += ' ' + simple_translate(ln)
    if buf:
        instr.append(' '.join(buf))
    if not instr:
        instr = [simple_translate('Combine the ingredients as written, shape as directed, and bake or cook until done.')]
    cleaned=[]
    for s in instr[:8]:
        s = re.sub(r'\s+', ' ', s).strip(' .;')
        if s:
            s=s[0].upper()+s[1:]
            cleaned.append(s + '.')
    return cleaned


def description_for(title, cat, text):
    et = english_title(title)
    if cat == 'cookies':
        return f'A family-style {et.lower()} recipe rewritten into a clearer step-by-step format while preserving the original character.'
    if cat == 'cakes':
        return f'A vintage {et.lower()} recipe from the family collection, organized for easier home baking.'
    if cat == 'breads':
        return f'A traditional enriched dough recipe from the family cookbook, clarified for modern use.'
    if cat == 'savory':
        return f'A savory family favorite rewritten from the handwritten notes into a usable recipe format.'
    return f'A preserved family recipe, lightly standardized and translated into clearer cookbook English.'

index=[]
for recipe in recipes:
    if recipe.get('is_blank'):
        continue
    rid = recipe['recipe_id']
    original_text = clean_text(recipe.get('full_original_text',''))
    lines = parse_lines(original_text)
    orig_title = infer_title(recipe)
    eng_title = english_title(orig_title)
    cat = category_for(orig_title, original_text)
    servings = extract_yield(original_text)
    prep_time, cook_time = extract_times(original_text)
    ingredients = build_ingredients(lines)
    instructions = build_instructions(lines)
    notes = []
    if recipe.get('page_notes'):
        notes.extend([n for n in recipe['page_notes'] if n])
    if 'data da' in original_text.lower() or 'dato a' in original_text.lower():
        notes.append('The handwritten note credits this recipe to a friend or family member; that provenance has been preserved in spirit.')
    nonna_notes = ' '.join(notes).strip()
    italian_transcription = original_text if recipe.get('language') in ('italian','mixed') else ''
    english_translation = simple_translate(original_text) if recipe.get('language') in ('italian','mixed') else original_text
    obj = {
        'recipe_id': rid,
        'original_title': orig_title,
        'english_title': eng_title,
        'description': description_for(orig_title, cat, original_text),
        'category': cat,
        'servings': servings,
        'prep_time': prep_time,
        'cook_time': cook_time,
        'ingredients': ingredients,
        'instructions': instructions,
        'italian_transcription': italian_transcription,
        'english_translation': english_translation,
        'nonna_notes': nonna_notes,
        'original_text': original_text,
    }
    (OUTDIR / f'{rid}.json').write_text(json.dumps(obj, ensure_ascii=False, indent=2))
    index.append({'recipe_id': rid, 'original_title': orig_title, 'english_title': eng_title, 'category': cat, 'file': f'{rid}.json'})

(OUTDIR / 'cookbook-index.json').write_text(json.dumps(index, ensure_ascii=False, indent=2))
print('wrote', len(index), 'recipes')
print('index', OUTDIR / 'cookbook-index.json')
