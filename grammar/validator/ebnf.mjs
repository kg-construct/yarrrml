// A matcher for grammars in the EBNF notation of XML 1.0 (section 6), as used by Turtle and the YARRRML specification:
//   [n] symbol ::= expression      'string' "string" #xN [a-z#xN-#xN] [^…] ( ) A? A* A+ A B A | B A - B   /* comment */
// It answers whether a whole string matches a symbol, without lexer and without tie-breaking rules:
// it computes every end position, so an ambiguous grammar is fine. A grammar must not be left-recursive.
//
// The validator checks the expressions of a document with it (../expressions.ebnf, a copy of the EBNF of the specification).

/** Parses the productions of an EBNF text; returns a Map from symbol to expression tree. */
export function parseEbnf(text) {
  const rules = new Map();
  const src = text.replace(/\/\*[\s\S]*?\*\//g, ' ');
  // a production starts with an optional [n], a symbol, and ::=
  const starts = [...src.matchAll(/(?:\[\d+\w*\]\s*)?([A-Za-z_][\w]*)\s*::=/g)];
  starts.forEach((m, k) => {
    const body = src.slice(m.index + m[0].length, k + 1 < starts.length ? starts[k + 1].index : src.length);
    if (rules.has(m[1])) throw new Error(`EBNF: ${m[1]} is defined twice`);
    rules.set(m[1], new ExprParser(body, m[1]).parse());
  });
  return rules;
}

class ExprParser {
  constructor(text, rule) { this.s = text; this.i = 0; this.rule = rule; }
  fail(msg) { throw new Error(`EBNF ${this.rule}: ${msg} at ${JSON.stringify(this.s.slice(this.i, this.i + 20))}`); }
  ws() { while (/\s/.test(this.s[this.i] ?? '')) this.i++; }
  peek() { this.ws(); return this.s[this.i]; }
  parse() { const e = this.alt(); if (this.peek() !== undefined) this.fail('unexpected text'); return e; }
  alt() {
    const items = [this.seq()];
    while (this.peek() === '|') { this.i++; items.push(this.seq()); }
    return items.length === 1 ? items[0] : { t: 'alt', items };
  }
  seq() {
    const items = [];
    while (true) {
      const c = this.peek();
      if (c === undefined || c === '|' || c === ')') break;
      items.push(this.diff());
    }
    if (!items.length) this.fail('empty sequence');
    return items.length === 1 ? items[0] : { t: 'seq', items };
  }
  diff() {
    const a = this.postfix();
    if (this.peek() === '-') { this.i++; return { t: 'diff', a, b: this.postfix() }; }
    return a;
  }
  postfix() {
    let e = this.primary();
    while (true) {
      const c = this.s[this.i]; // no white space before ? * +
      if (c === '?') e = { t: 'opt', e };
      else if (c === '*') e = { t: 'star', e };
      else if (c === '+') e = { t: 'plus', e };
      else break;
      this.i++;
    }
    return e;
  }
  primary() {
    const c = this.peek();
    if (c === '(') { this.i++; const e = this.alt(); if (this.peek() !== ')') this.fail('missing )'); this.i++; return e; }
    if (c === "'" || c === '"') {
      const end = this.s.indexOf(c, this.i + 1);
      if (end < 0) this.fail('unclosed string');
      const str = this.s.slice(this.i + 1, end);
      this.i = end + 1;
      return { t: 'str', cps: Array.from(str, ch => ch.codePointAt(0)) };
    }
    if (c === '[') return this.charClass();
    if (c === '#') { const cp = this.hex(); return { t: 'class', neg: false, ranges: [[cp, cp]] }; }
    const m = /^[A-Za-z_]\w*/.exec(this.s.slice(this.i));
    if (!m) this.fail('expected a symbol');
    this.i += m[0].length;
    return { t: 'ref', name: m[0] };
  }
  hex() {
    const m = /^#x([0-9A-Fa-f]+)/.exec(this.s.slice(this.i));
    if (!m) this.fail('expected #xN');
    this.i += m[0].length;
    return parseInt(m[1], 16);
  }
  charClass() {
    this.i++; // [
    const neg = this.s[this.i] === '^';
    if (neg) this.i++;
    const ranges = [];
    const one = () => {
      if (this.s.startsWith('#x', this.i)) return this.hex();
      const cp = this.s.codePointAt(this.i);
      this.i += cp > 0xffff ? 2 : 1;
      return cp;
    };
    while (this.s[this.i] !== ']') {
      if (this.i >= this.s.length) this.fail('unclosed [');
      const a = one();
      if (this.s[this.i] === '-' && this.s[this.i + 1] !== ']') { this.i++; ranges.push([a, one()]); }
      else ranges.push([a, a]);
    }
    this.i++; // ]
    return { t: 'class', neg, ranges };
  }
}

/**
 * A matcher of a grammar: matches(symbol, text) is true when the whole text matches the symbol;
 * matches.explain(symbol, text) also gives, when it does not, the position (0-based, in characters) of the first character
 * that no way of matching gets past: text.length when the text ends too early.
 */
export function ebnfMatcher(rules, externals = new Map()) {
  const all = new Map([...externals, ...rules]);
  for (const [name, e] of all) checkRefs(e, all, name);
  const explain = (symbol, text) => {
    if (!all.has(symbol)) throw new Error(`EBNF: no symbol ${symbol}`);
    const cps = Array.from(text, ch => ch.codePointAt(0));
    // the B of A - B is matched apart (sub): what it consumes is not progress
    const ctx = { memo: new Map(), furthest: 0, record: true };
    ctx.sub = { memo: new Map(), furthest: 0, record: false, sub: null };
    ctx.sub.sub = ctx.sub;
    const matches = ends({ t: 'ref', name: symbol }, 0, cps, all, ctx).has(cps.length);
    return { matches, position: matches ? null : Math.min(ctx.furthest, cps.length) };
  };
  const matches = (symbol, text) => explain(symbol, text).matches;
  matches.explain = explain;
  return matches;
}

function checkRefs(e, all, where) {
  if (e.t === 'ref' && !all.has(e.name)) throw new Error(`EBNF ${where}: ${e.name} is not defined`);
  for (const k of ['e', 'a', 'b']) if (e[k]) checkRefs(e[k], all, where);
  for (const x of e.items ?? []) checkRefs(x, all, where);
}

/** Every position where e, starting at i, can end. */
function ends(e, i, cps, all, ctx) {
  let byPos = ctx.memo.get(e);
  if (!byPos) ctx.memo.set(e, byPos = new Map());
  const known = byPos.get(i);
  if (known) return known;
  const out = new Set();
  byPos.set(i, out); // a left-recursive grammar would see this empty set
  const reached = j => { if (ctx.record && j > ctx.furthest) ctx.furthest = j; };
  switch (e.t) {
    case 'ref': for (const j of ends(all.get(e.name), i, cps, all, ctx)) out.add(j); break;
    case 'str': {
      let k = 0;
      while (k < e.cps.length && cps[i + k] === e.cps[k]) k++;
      reached(i + k); // also a part of the string
      if (k === e.cps.length) out.add(i + k);
      break;
    }
    case 'class': {
      const c = cps[i];
      if (c !== undefined && e.ranges.some(([a, b]) => c >= a && c <= b) !== e.neg) { out.add(i + 1); reached(i + 1); }
      break;
    }
    case 'alt': for (const x of e.items) for (const j of ends(x, i, cps, all, ctx)) out.add(j); break;
    case 'seq': {
      let from = new Set([i]);
      for (const x of e.items) {
        const next = new Set();
        for (const p of from) for (const j of ends(x, p, cps, all, ctx)) next.add(j);
        from = next;
      }
      for (const j of from) out.add(j);
      break;
    }
    case 'opt': out.add(i); for (const j of ends(e.e, i, cps, all, ctx)) out.add(j); break;
    case 'star': case 'plus': {
      if (e.t === 'star') out.add(i);
      let frontier = [i];
      const seen = new Set([i]);
      while (frontier.length) {
        const next = [];
        for (const p of frontier) for (const j of ends(e.e, p, cps, all, ctx)) {
          out.add(j);
          if (!seen.has(j)) { seen.add(j); next.push(j); }
        }
        frontier = next;
      }
      break;
    }
    case 'diff': {
      // A is matched apart, and its progress counts only up to the character before the shortest match of B
      // (such as the $ of $( in TEXT ::= CHAR+ - ( CHAR* '$(' CHAR* )), which is where B starts to rule A out.
      const not = ends(e.b, i, cps, all, ctx.sub);
      const inA = { memo: new Map(), furthest: 0, record: true, sub: ctx.sub };
      for (const j of ends(e.a, i, cps, all, inA)) if (!not.has(j)) out.add(j);
      reached(Math.min(inA.furthest, not.size ? Math.min(...not) - 1 : Infinity));
      break;
    }
    default: throw new Error(`EBNF: unknown node ${e.t}`);
  }
  return out;
}
