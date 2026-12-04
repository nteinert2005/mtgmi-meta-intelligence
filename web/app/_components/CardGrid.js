"use client";

import { useState } from "react";
import CardTile from "./CardTile";
import { COLOR_DOT } from "./colors";

function matches(card, color) {
  if (color === null) return true;
  if (color === "C") return card.colors.length === 0;
  return card.colors.includes(color);
}

const SORTS = {
    gih: (a, b) => b.gih_wr - a.gih_wr,
    adj: (a, b) => (a.adj_rank ?? Infinity) - (b.adj_rank ?? Infinity),
    ata: (a, b) => a.ata - b.ata,
};

const FILTERS = [null, "W", "U", "B", "R", "G", "C"];

export default function CardGrid({ cards }){

    const [ sortBy, setSortBy ] = useState("gih");
    const [ color, setColor] = useState(null);

    const shown = cards.filter((c) => matches(c, color)).sort(SORTS[sortBy]);
    
    return(
        <div> 
            <div className="mb-6 flex flex-wrap items-center gap-3">
                { FILTERS.map((c) => (
                    <button
                        aria-pressed={color === c}
                        className={`flex h-9 gap-2 min-w-9 items-center justify-center rounded-control border border-line bg-raised px-2 ${
                            color === c ? "ring-2 ring-accent" : ""
                        }`}
                        onClick={() => setColor(color === c ? null : c )}
                        type="button" 
                        key={c ?? "All"}
                    >
                        {COLOR_DOT[c] && <span className={`size-3 rounded-full ${COLOR_DOT[c]}`} />}
                        <span>
                            {c ?? "All"}
                        </span>
                    </button>
                ))}
                <select className="rounded-control border border-line bg-raised px-3 py-2" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
                    <option value="gih"> GIH win rate</option>
                    <option value="adj"> Skill-adjusted</option>
                    <option value="ata">Pick order (ATA)</option>
                </select>
                <span className="stat text-sm text-muted">{shown.length} cards </span>
            </div>
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
                {shown.map((card) => <CardTile key={card.oracle_id} card={card} />)}
            </div>
        </div> 
    )
}