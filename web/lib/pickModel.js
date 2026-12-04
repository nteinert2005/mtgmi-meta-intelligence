function dot(a, b) {
    let s = 0
    for (let i = 0; i < a.length; i++) s += a[i] * b[i];
    return s;
}

function linear(W, b, x) {
    return W.map((row, o) => dot(row, x) + b[o])
}

function relu(x) {
    return x.map((v) => Math.max(0, v))
}

function add(a, b) {
    return a.map((v, i) => v + b[i])
}


export function createPickModel(weights) {
  const { names, dim, card_emb, card_bias, pos_emb, w1, b1, w2, b2 } = weights;
  const INDEX = new Map(names.map((n, i) => [n, i]));

  function indexOf(name) {
    const i = INDEX.get(name);
    if (i === undefined) throw new Error(`Unknown card: ${name}`);
    return i;
  }

  function predict({ pack, pool, pos }) {
    const sum = new Array(dim).fill(0);
    let total = 0
    for (const [name, count] of Object.entries(pool)) {
        const e = card_emb[indexOf(name)];
        for(let k = 0; k < dim; k++) sum[k] += count * e[k];
        total += count;
    }

    const poolVec = sum.map((v) => v / Math.max(1, total));

    const h1 = relu(linear(w1, b1, poolVec))
    const want = add(linear(w2, b2, h1), pos_emb[pos])
    const scores = pack.map((name) => {
        const i = indexOf(name);
        return dot(want, card_emb[i]) + card_bias[i];
    })

    const top = Math.max(...scores);
    const exps = scores.map((s) => Math.exp(s - top));
    const z = exps.reduce((a, b) => a + b, 0);

    return pack 
        .map((name, j) => ({
            name, prob: exps[j] / z
        }))
        .sort((a, b) => b.prob - a.prob)
  }

  return { predict };
}