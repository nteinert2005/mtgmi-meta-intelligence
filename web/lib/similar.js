import model from "@/data/cards/FRA_model.json"

function dot(a, b) {
    let s = 0
    for (let i = 0; i < a.length; i++) s += a[i] * b[i];
    return s;
}

const UNIT = model.card_emb.map((v) => {
    const len = Math.sqrt(dot(v, v));
    return v.map((x) => x / len)
})

const INDEX = new Map(model.names.map((n, i) => [n, i]));

export function similarCards(name, k = 5) {
    const i = INDEX.get(name);
    if ( i === undefined) return [];
    return model.names
        .map((other, j) => ({
            name: other,
            similiarity: dot(UNIT[i], UNIT[j])
        }))
        .filter((c) => c.name !== name)
        .sort((a, b) => b.similiarity - a.similiarity)
        .slice(0, k)
}