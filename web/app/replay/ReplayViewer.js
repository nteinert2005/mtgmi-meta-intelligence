"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useState, useMemo } from "react";
import weights from "@/data/cards/FRA_model.json"
import { createPickModel } from "@/lib/pickModel";

const model = createPickModel(weights)

const BUTTON = "rounded-control border border-line bg-raised px-3 py-2 disabled:opacity-40"

function poolBefore(picks, step){
    const pool = {};
    for (const p of picks.slice(0, step)) pool[p.pick] = (pool[p.pick] ?? 0) + 1
    return pool;
}

export default function ReplayViewer({ drafts, cards }){
    const [draftIdx, setDraftIdx] = useState(0);
    const [ step, setStep] = useState(0);
    const draft = drafts[draftIdx]

    useEffect(() => {
        const last = draft.picks.length - 1;
        function onKey(e){
            if (e.key === "ArrowRight") setStep((s) => Math.min(last, s + 1));
            if (e.key === "ArrowLeft") setStep((s) => Math.max(0, s - 1));
        }
        window.addEventListener("keydown", onKey);
        return () => window.removeEventListener("keydown", onKey);
    }, [draft]);

    const results = useMemo(
    () => draft.picks.map((p, i) => model.predict({ pack: p.pack, pool: poolBefore(draft.picks, i), pos: i })),
    [draft],
  );

    const pick = draft.picks[step];
    const ranked = results[step];
    const agreed = results.slice(0, step +1).filter((r, i) => r[0].name === draft.picks[i].pick).length;

    return(
        <div>
            <div className="mb-6 flex flex-wrap items-center gap-3">
            <select
                className="rounded-control border border-line bg-raised px-3 py-2"
                value={draftIdx}
                onChange={(e) => {
                    setDraftIdx(Number(e.target.value));
                    setStep(0)
                }}
            >
                { drafts.map((d, i) => (
                    <option key={d.id} value={i}>
                        Draft {i + 1} · {d.wins}–{d.losses}
                    </option>
                ))}
            </select>
            <button type="button" className={BUTTON} disabled={step === 0} onClick={() => setStep((s) => Math.max(0, s-1))}>
                ← Prev
            </button>
            <span className="stat min-w-32 text-center">
                Pack {Math.floor(step / 14) + 1} · Pick {(step % 14) + 1}
            </span>
            <button type="button" className={BUTTON} disabled={step === draft.picks.length - 1}
                onClick={() => setStep((s) => Math.min(draft.picks.length - 1, s + 1))}>
                Next →
            </button>
            <span className="stat ml-auto text-sm text-muted">
                Agreed on {agreed} of {step + 1}
            </span>
            </div>
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
  {ranked.map(({ name, prob }) => (
    <PackCard
      key={name}
      name={name}
      prob={prob}
      card={cards[name]}
      isModel={name === ranked[0].name}
      isActual={name === pick.pick}
    />
  ))}
</div>
        </div>
    )
}



const RING = {
    agreed: "ring-2 ring-up",
    actual: "ring-2 ring-up",
    model: "ring-2 ring-accent", 
    none: ""
}

const LABEL = {
    agreed: { text: "Agreed", className: "text-up"},
    actual: { text: "Drafter's pick", className: "text-up"},
    model: { text: "Model's pick", className: "text-accent"}
}

function PackCard({ name, prob, card, isModel, isActual }) {
  const state =
    isModel && isActual ? "agreed" : isActual ? "actual" : isModel ? "model" : "none";
  const label = LABEL[state];

  return (
    <Link
      href={`/cards/${card.slug}`}
      className={`block rounded-panel border border-line bg-surface p-3 ${RING[state]}`}
    >
      <Image unoptimized className="h-auto w-full rounded-[4.75%]"
        width={488} height={680} src={card.image} alt={name} />
      <p className="mt-2 truncate text-sm font-medium">{name}</p>
      <div className="stat flex justify-between text-sm">
        <span>{(prob * 100).toFixed(1)}%</span>
        {label && <span className={label.className}>{label.text}</span>}
      </div>
      <div className="mt-1 h-1.5 rounded-full bg-raised">
        <div className="h-full rounded-full bg-accent" style={{ width: `${prob * 100}%` }} />
      </div>
    </Link>
  );
}