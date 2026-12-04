import { test } from "node:test"
import assert from "node:assert/strict"
import weights from "../data/cards/FRA_model.json" with {
    type: "json"
}
import pick from "./fixtures/FRA_pick_101.json" with {
    type: "json"
}
import { createPickModel } from "../lib/pickModel.js"

test("Matches PyTorch on validation pick 101", () => {
    const model = createPickModel(weights)
    const results = model.predict(pick)
    
    assert.equal(results.length, pick.pack.length)
    assert.equal(results[0].name, pick.actual)

    for (const { name, prob } of results ){
        const expected = pick.expected[name];
        assert.ok(
            Math.abs(prob - expected) < 0.001, 
            `${name}: got ${prob.toFixed(4)}, PyTorch says ${expected}`
        )
    }

    const total = results.reduce((s, r) => s + r.prob, 0);
    assert.ok(Math.abs(total -1) < 1e-9, `sum is ${total}`)
})