import Image from "next/image";

const COLOR_DOT = {
  W: "bg-mtg-w",
  U: "bg-mtg-u",
  B: "bg-mtg-b",
  R: "bg-mtg-r",
  G: "bg-mtg-g",
};

export default function Home() {
  return (
    <main className="mx-auto max-w-5xl p-8">
      <h1 className="text-5xl font-bold tracking-tight">
        Draft <span className="text-accent">smarter.</span>
      </h1>

      <div className="mt-8 max-w-xs rounded-panel border border-line bg-surface p-5">
        <p className="text-[11px] uppercase tracking-[0.08em] text-muted"> GIH win rate </p> 
        <p className="stat mt-1 text-4xl font-semibold">
          73.4<span className="text-lg text-muted">%</span>
        </p>
        <p className="stat mt-1 text-sm text-up">▲ 141</p>
      </div>

      <div className="mt-4 flex gap-2">
        {["W", "U", "B", "R", "G"].map((c) => (
          <span key={c} className={`size-3 rounded-full ${COLOR_DOT[c]}`} />
        ))}
      </div>
    </main>
  )
}