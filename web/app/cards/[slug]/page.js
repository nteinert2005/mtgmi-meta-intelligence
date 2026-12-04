import { Suspense } from "react";
import Link from "next/link";
import { getCard, getCardByName, getCards } from "@/lib/cards";
import Image from "next/image";
import { slugify } from "@/lib/slug";
import { notFound } from "next/navigation";
import { COLOR_DOT } from "@/app/_components/colors";
import { similarCards } from "@/lib/similar";
import CardTile from "@/app/_components/CardTile";


export function generateStaticParams() {
  return getCards().map((card) => ({ slug: slugify(card.name) }));
}

export async function generateMetadata({ params }) {
  const { slug } = await params;
  const card = getCard(slug);
  return { title: card ? `${card.name} · MTG Meta Intelligence` : "Card not found" };
}

export default function CardPage({ params }) {
  return (
    <main className="mx-auto max-w-5xl p-8 w-full">
      <Link href="/" className="text-sm text-muted hover:text-text">← All cards</Link>
      <Suspense fallback={<CardSkeleton />}>
        <CardDetails params={params} />
      </Suspense>
    </main>
  );
}


function Movement({ moved }) {
  if (moved > 0) return <p className="text-sm"><span className="text-up">▲ {moved}</span> vs. GIH rank</p>;
  if (moved < 0) return <p className="text-sm"><span className="text-down">▼ {Math.abs(moved)}</span> vs. GIH rank</p>;
  return <p className="text-sm text-muted">Same as GIH rank</p>;
}

async function CardDetails({ params }) {
  const { slug } = await params;
  const card = getCard(slug);
  if (!card) notFound();

  return (
    <>
    <div className="grid gap-8 mt-6 md:grid-cols-[320px_1fr]">
        <div>
            <Image 
                className="w-full h-auto rounded-[4.75%]"
                unoptimized 
                width={488} 
                height={680} 
                src={card.image_url} 
                alt={card.name} 
            /> 

        </div>
        <div className="space-y-4">
            <h1 className="text-4xl font-bold tracking-tight">
                {card.name}
            </h1>
            <p className="text-muted">{card.type_line}</p>
            <p className="text-muted">{card.mana_cost}</p>
            <p className="capitalize text-muted">{card.rarity}</p>
            <div className="mt-2 flex gap-1">
                                {card.colors.map((c) => (
                                    <span key={c} className={`size-2.5 rounded-full ${COLOR_DOT[c]}`} />
                                ))}
                            </div>
            <div className="grid grid-cols-3 gap-4">
                <div className="rounded-panel border border-line bg-surface p-5">
                    <p className="text-[11px] uppercase tracking-[0.08em] text-muted"> GIH Win Rate </p>
                    { card.gih_games < 500 ? (
                        <p className="stat mt-1 text-muted">Not enough games</p>
                    )
                    : (
                        <>
                    <p className="stat mt-1 text-3xl font-semibold">{(card.gih_wr * 100).toFixed(1)}%</p>
                    <p className="text-sm text-muted">{card.gih_games.toLocaleString("en-US")} games</p>
                    </>
                    )}
                </div>
                <div className="rounded-panel border border-line bg-surface p-5">
                    <p className="text-[11px] uppercase tracking-[0.08em] text-muted"> Skill-Adjusted </p>
                    { card.gih_games < 500 ? (
                        <p className="stat mt-1 text-muted">Not enough games </p>
                    ):
                    <>
                    <p className="stat mt-1 text-3xl font-semibold">#{card.adj_rank}</p>
                    <Movement moved={card.moved} />
                    </>}
                </div>
                <div className="rounded-panel border border-line bg-surface p-5">
                    <p className="text-[11px] uppercase tracking-[0.08em] text-muted"> Average Pick </p>
                    <p className="stat mt-1 text-3xl font-semibold">{card.ata}</p>
                    <p className="text-sm text-muted">picked {card.times_picked.toLocaleString("en-US")} times </p>
                </div>
            </div>
            <a className="inline-block text-sm text-accent hover:underline" href={card.scryfall_uri} target="_blank" rel="noopener noreferrer">
              ↗ View on Scryfall 
            </a>
        </div>
    </div>
    <section className="mt-12">
            <h2 className="text-xl font-semibold"> Drafted like: </h2>
            <p className="mt-1 text-sm text-muted">
                Cards the pick model treats most similarly; wanted by the same kind of people. 
            </p>
            <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
                {similarCards(card.name).map((s) => (
                    <CardTile key={s.name} card={getCardByName(s.name)} /> 
                ))}
            </div>
        </section>
        </>
    
  )
}


function CardSkeleton() {
  return (
    <div className="mt-6 grid gap-8 md:grid-cols-[320px_1fr]">
      <div className="aspect-[488/680] animate-pulse rounded-[4.75%] bg-raised" />
      <div className="space-y-4">
        <div className="h-10 w-2/3 animate-pulse rounded-control bg-raised" />
        <div className="h-5 w-1/2 animate-pulse rounded-control bg-raised" />
        <div className="grid grid-cols-3 gap-4">
          <div className="h-28 animate-pulse rounded-panel bg-raised" />
          <div className="h-28 animate-pulse rounded-panel bg-raised" />
          <div className="h-28 animate-pulse rounded-panel bg-raised" />
        </div>
      </div>
    </div>
  );
}