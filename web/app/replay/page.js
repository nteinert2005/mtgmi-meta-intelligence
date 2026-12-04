import replays from "@/data/replays/FRA.json"
import { getCards } from "@/lib/cards"
import { slugify } from "@/lib/slug"
import ReplayViewer from "./ReplayViewer"
import Link from "next/link"

export const metadata = {
    title: "Draft replay - MTG Meta Intelligence"
}

export default function ReplayPage(){
    const cards = Object.fromEntries(
        getCards().map((c) => [c.name, {
            image: c.image_url, 
            slug: slugify(c.name)
        }])
    )

    return (
        <main className="mx-auto max-w-7xl p-8">
            <Link href="/"> All Cards </Link>
            <h1 className="text-4xl font-bold tracking-tight">
                Draft replay
            </h1>
            <p className="mt-1 mb-8 max-w-2xl text-muted">
                Ten drafts the model never saw in training. At each pick: the model ranking, the drafter actual pick and where they agree. 
            </p>
            <ReplayViewer drafts={replays} cards={cards} /> 
        </main>
    )
}